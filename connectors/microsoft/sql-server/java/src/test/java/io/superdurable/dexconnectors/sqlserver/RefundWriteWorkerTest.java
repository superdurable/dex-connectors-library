// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sqlserver;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.node.TextNode;
import io.superdurable.dex.FlowResult;
import io.superdurable.dex.FlowStatus;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.MutationDefinition;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import java.math.BigDecimal;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.Collections;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

final class RefundWriteWorkerTest {
    @TempDir Path directory;

    @Test void validatesWritesBeforeOpeningAConnection() throws Exception {
        SqlServerClient client = new SqlServerClient(
                new SqlServerConfig("127.0.0.1", 1433, "fixture", "fixture", SqlServerConfig.Encryption.MANDATORY,
                        java.time.Duration.ZERO, java.time.Duration.ZERO, 0, 0),
                call -> { throw new AssertionError("invalid SQL reached the connection"); });
        Mutation<ExecuteStatementInput, StatementExecution> operation = client.executeStatement();
        assertWriteBranch(invoke(operation, "SELECT 1", null, false), "defect", FailureKind.VALIDATION);
        assertWriteBranch(invoke(operation, "UPDATE dbo.ledger SET n=1; COMMIT", null, false),
                "defect", FailureKind.VALIDATION);
        assertWriteBranch(invoke(operation, "UPDATE dbo.ledger SET n=1", -1L, false),
                "defect", FailureKind.VALIDATION);
    }

    @Tag("tds")
    @Test void countsTriggerUpdatesAndDistinguishesWriteFailures() throws Exception {
        Mutation<ExecuteStatementInput, StatementExecution> operation = SqlServerTestWorker.fixture().executeStatement();
        String counts = "UPDATE dbo.fixture_trigger_counts SET n = 1";
        assertEquals(3, assertWriteBranch(invoke(operation, counts, 3L, false), "completed", null).rowsAffected);
        assertWriteBranch(invoke(operation, counts, 2L, false), "limitExceeded", FailureKind.CONFLICT);
        assertWriteBranch(invoke(operation, counts, null, true), "defect", FailureKind.VALIDATION);
        assertWriteBranch(invoke(operation, "UPDATE dbo.fixture_large SET n = 1 OUTPUT inserted.n", null, true),
                "limitExceeded", FailureKind.RESPONSE_TOO_LARGE);
        assertWriteBranch(invoke(operation, "UPDATE dbo.fixture_extra SET n = 1 OUTPUT inserted.n", null, true),
                "invalidResponse", FailureKind.PROTOCOL);
        assertWriteBranch(invoke(operation, "UPDATE dbo.fixture_missing SET n = 1", null, false),
                "providerRejected", FailureKind.NOT_FOUND);
        MutationAttempt<StatementExecution> lost = invoke(operation, "UPDATE dbo.fixture_unknown_commit SET n = 1", null, false);
        assertEquals(MutationAttempt.Kind.RETRY, lost.getKind());
        assertEquals(FailureKind.AVAILABILITY, lost.getFailure().getKind());
        MutationAttempt<StatementExecution> rejected = invoke(operation, "UPDATE dbo.fixture_reject_commit SET n = 1", null, false);
        assertWriteBranch(rejected, "providerRejected", FailureKind.CONFLICT);
        assertEquals("3902", rejected.getReceipt().getMetadata().get("errorNumber"));
    }

    @Tag("tds-dex-dev")
    @Test void retriesLostCommitWithTheSameIdempotencyKey() throws Exception {
        SqlServerClient client = SqlServerTestWorker.fixture();
        String order = "sql-server-java-retry-" + UUID.randomUUID();
        FlowResult result = record(client, order);
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        assertEquals(0, result.getSingleOutput(StatementExecution.class).rowsAffected);
        assertEquals("81.50", scalar(client,
                "SELECT amount_usd FROM dbo.refund_ledger WHERE order_id = @p1", "amount_usd", order));
    }

    @Tag("tds-dex-dev")
    @Test void retainsTheCommitFenceAcrossADexRetry() throws Exception {
        SqlServerClient client = SqlServerTestWorker.fixture();
        BigDecimal before = dailyTotal(client, "2026-12-02");
        AtomicInteger attempts = new AtomicInteger();
        Mutation<ExecuteStatementInput, StatementExecution> operation = client.executeStatementNonIdempotent();
        Mutation<ExecuteStatementInput, StatementExecution> retryLostResult =
                new Mutation<ExecuteStatementInput, StatementExecution>() {
            @Override public MutationDefinition definition() { return operation.definition(); }
            @Override public String idempotencyKey(CallId id, ExecuteStatementInput input) {
                return operation.idempotencyKey(id, input);
            }
            @Override public MutationAttempt<StatementExecution> invoke(Call call, ExecuteStatementInput input)
                    throws InterruptedException {
                MutationAttempt<StatementExecution> outcome = operation.invoke(call, input);
                assertEquals(MutationAttempt.Kind.UNCERTAIN, outcome.getKind());
                if (attempts.incrementAndGet() == 1) {
                    // Simulate Dex losing the uncertain result after recording the COMMIT claim.
                    return MutationAttempt.retry(outcome.getFailure());
                }
                return outcome;
            }
        };
        FlowResult result = SqlServerTestWorker.run(directory, new AddToDailyTotalFlow(retryLostResult),
                new AddToDailyTotalFlow.Adjustment("2026-12-02", "17.00"));
        assertEquals(FlowStatus.FAILED, result.getStatus());
        assertTrue(result.getErrorMessage().contains("Reconcile the daily total"), result.getErrorMessage());
        assertEquals(2, attempts.get());
        assertEquals(before.add(new BigDecimal("17.00")), dailyTotal(client, "2026-12-02"));
    }

    @Tag("tds-dex-dev")
    @Test void retriesWhenSqlServerConfirmsTheCommitWasRolledBack() throws Exception {
        SqlServerClient client = SqlServerTestWorker.fixture();
        String date = "2026-12-03";
        BigDecimal before = dailyTotal(client, date);
        AtomicInteger attempts = new AtomicInteger();
        Mutation<ExecuteStatementInput, StatementExecution> operation = client.executeStatementNonIdempotent();
        Mutation<ExecuteStatementInput, StatementExecution> observeAttempts =
                new Mutation<ExecuteStatementInput, StatementExecution>() {
            @Override public MutationDefinition definition() { return operation.definition(); }
            @Override public String idempotencyKey(CallId id, ExecuteStatementInput input) {
                return operation.idempotencyKey(id, input);
            }
            @Override public MutationAttempt<StatementExecution> invoke(Call call, ExecuteStatementInput input)
                    throws InterruptedException {
                MutationAttempt<StatementExecution> outcome = operation.invoke(call, input);
                if (attempts.incrementAndGet() == 1) {
                    assertEquals(MutationAttempt.Kind.RETRY, outcome.getKind());
                    assertEquals(FailureKind.CONFLICT, outcome.getFailure().getKind());
                }
                return outcome;
            }
        };
        FlowResult result = SqlServerTestWorker.run(directory, new AddToDailyTotalFlow(observeAttempts),
                new AddToDailyTotalFlow.Adjustment(date, "17.00"));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        assertEquals(2, attempts.get());
        assertEquals(before.add(new BigDecimal("17.00")), dailyTotal(client, date));
    }

    @Tag("dex-dev")
    @Test void commitsBothExamplesAgainstNativeSqlServerAndRollsBackABoundedWrite() throws Exception {
        SqlServerClient client = SqlServerTestWorker.fixture();
        String order = "sql-server-java-order-" + UUID.randomUUID();
        FlowResult record = record(client, order);
        assertEquals(FlowStatus.COMPLETED, record.getStatus(), record.getErrorMessage());
        StatementExecution inserted = record.getSingleOutput(StatementExecution.class);
        assertEquals(1, inserted.rowsAffected);
        assertEquals("81.50", inserted.rows.get(0).get("amount_usd").textValue());

        Mutation<ExecuteStatementInput, StatementExecution> write = client.executeStatement();
        assertWriteBranch(invoke(write, "UPDATE dbo.refund_ledger SET amount_usd = 0 "
                + "OUTPUT inserted.amount_usd AS amount_usd WHERE order_id = @p1", 0L, true, TextNode.valueOf(order)), "limitExceeded", FailureKind.CONFLICT);
        assertEquals("81.50", scalar(client,
                "SELECT amount_usd FROM dbo.refund_ledger WHERE order_id = @p1", "amount_usd", order));

        String date = "2026-12-01";
        BigDecimal before = dailyTotal(client, date);
        FlowResult adjustment = SqlServerTestWorker.run(directory,
                new AddToDailyTotalFlow(client.executeStatementNonIdempotent()),
                new AddToDailyTotalFlow.Adjustment(date, "17.00"));
        assertEquals(FlowStatus.COMPLETED, adjustment.getStatus(), adjustment.getErrorMessage());
        assertEquals(1, adjustment.getSingleOutput(StatementExecution.class).rowsAffected);
        assertEquals(before.add(new BigDecimal("17.00")), dailyTotal(client, date));
    }

    private FlowResult record(SqlServerClient client, String order) throws Exception {
        return SqlServerTestWorker.run(directory, new RecordRefundFlow(client.executeStatement()),
                new RecordRefundFlow.Refund(order, "81.50"));
    }

    private static BigDecimal dailyTotal(SqlServerClient client, String date) throws Exception {
        return new BigDecimal(scalar(client, "SELECT total_usd FROM dbo.refund_daily_totals WHERE refund_date = @p1",
                "total_usd", date));
    }

    private static String scalar(SqlServerClient client, String sql, String column, String value) throws Exception {
        QueryAttempt<RowSet> read = client.queryRows().invoke(
                Call.create(CallId.of(UUID.randomUUID().toString()),
                        new ConnectionRef("microsoft-sql-server", LookupRefundFlow.CONNECTION_NAME),
                        client.queryRows().definition().getOperation(), null, 1),
                new QueryRowsInput(sql, Collections.singletonList(TextNode.valueOf(value))));
        assertFalse(read.isRetry(), () -> String.valueOf(read.getFailure()));
        assertEquals("completed", read.getBranch(), () -> String.valueOf(read.getFailure()));
        assertEquals(1, read.getValue().rows.size());
        return read.getValue().rows.get(0).get(column).textValue();
    }

    private static MutationAttempt<StatementExecution> invoke(Mutation<ExecuteStatementInput, StatementExecution> operation,
            String sql, Long max, boolean output, TextNode... parameters) throws Exception {
        Call call = Call.create(CallId.of(UUID.randomUUID().toString()),
                new ConnectionRef("microsoft-sql-server", LookupRefundFlow.CONNECTION_NAME),
                operation.definition().getOperation(), null, 1);
        return operation.invoke(call, new ExecuteStatementInput(sql, Arrays.asList(parameters), 0, max, output));
    }

    private static StatementExecution assertWriteBranch(MutationAttempt<StatementExecution> result,
            String branch, FailureKind failure) {
        assertEquals(MutationAttempt.Kind.BRANCH, result.getKind(), () -> String.valueOf(result.getFailure()));
        assertEquals(branch, result.getBranch(), () -> String.valueOf(result.getFailure()));
        assertEquals(failure, result.getFailure() == null ? null : result.getFailure().getKind());
        return result.getValue();
    }
}
