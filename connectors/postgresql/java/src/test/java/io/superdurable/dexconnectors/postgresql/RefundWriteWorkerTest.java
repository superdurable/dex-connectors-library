// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.postgresql;

import com.fasterxml.jackson.databind.node.TextNode;
import io.superdurable.dex.FlowResult;
import io.superdurable.dex.FlowStatus;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.MutationDefinition;
import java.nio.file.Path;
import java.time.LocalDate;
import java.util.UUID;
import java.util.concurrent.ThreadLocalRandom;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import static io.superdurable.dexconnectors.postgresql.ExecuteStatementTest.completed;
import static io.superdurable.dexconnectors.postgresql.ExecuteStatementTest.scalar;
import static io.superdurable.dexconnectors.postgresql.ExecuteStatementTest.write;
import static org.junit.jupiter.api.Assertions.*;

@Tag("dex-dev")
final class RefundWriteWorkerTest {
    @TempDir Path directory;

    @Test void retriesLostCommitOnARepeatSafeRefundWithoutDuplicatingIt() throws Exception {
        verifyRelayFixture();
        PostgreSqlClient direct = PostgreSqlTestWorker.fixture();
        try (CommitRelay relay = new CommitRelay(Integer.parseInt(QueryRowsTest.setting("PORT")))) {
            PostgreSqlClient proxied = PostgreSqlTestWorker.fixture(relay.port());
            String order = "dex-java-lost-ack-" + UUID.randomUUID();
            FlowResult result = PostgreSqlTestWorker.run(directory, new RecordRefundFlow(proxied.executeStatement()),
                    new RecordRefundFlow.Refund(order, "81.50"));
            assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
            StatementExecution confirmed = result.getSingleOutput(StatementExecution.class);
            assertEquals("INSERT", confirmed.command);
            assertEquals(0, confirmed.rowsAffected);
            assertEquals(2, relay.sessions());
            assertEquals("1", scalar(direct, "select count(*) as value from refund_ledger where order_id = $1",
                    TextNode.valueOf(order)).asText());
            assertEquals("81.50", scalar(direct, "select amount_usd as value from refund_ledger where order_id = $1",
                    TextNode.valueOf(order)).asText());
        }
    }

    @Test void retainsTheFencedCommitClaimAcrossARealDexRetry() throws Exception {
        verifyRelayFixture();
        PostgreSqlClient direct = PostgreSqlTestWorker.fixture();
        String date = unusedDate();
        try (CommitRelay relay = new CommitRelay(Integer.parseInt(QueryRowsTest.setting("PORT")))) {
            PostgreSqlClient proxied = PostgreSqlTestWorker.fixture(relay.port());
            AtomicInteger observedAttempts = new AtomicInteger();
            Mutation<ExecuteStatementInput, StatementExecution> operation = proxied.executeStatementNonIdempotent();
            Mutation<ExecuteStatementInput, StatementExecution> loseFirstResult =
                    new Mutation<ExecuteStatementInput, StatementExecution>() {
                @Override public MutationDefinition definition() { return operation.definition(); }
                @Override public String idempotencyKey(CallId id, ExecuteStatementInput input) {
                    return operation.idempotencyKey(id, input);
                }
                @Override public MutationAttempt<StatementExecution> invoke(Call call, ExecuteStatementInput input)
                        throws InterruptedException {
                    MutationAttempt<StatementExecution> outcome = operation.invoke(call, input);
                    int attempt = observedAttempts.incrementAndGet();
                    assertEquals(MutationAttempt.Kind.UNCERTAIN, outcome.getKind());
                    if (attempt == 1) {
                        // Force a retry as if the first outcome was lost after the claim heartbeat.
                        return MutationAttempt.retry(outcome.getFailure());
                    }
                    return outcome;
                }
            };
            FlowResult result = PostgreSqlTestWorker.run(directory, new AddToDailyTotalFlow(loseFirstResult),
                    new AddToDailyTotalFlow.Adjustment(date, "17.30"));
            assertEquals(FlowStatus.FAILED, result.getStatus());
            assertTrue(result.getErrorMessage().contains("Reconcile the daily total"), result.getErrorMessage());
            assertEquals(2, observedAttempts.get());
            assertEquals(1, relay.sessions());
            assertEquals("17.30", dailyTotal(direct, date));
        }
    }

    @Test void retriesAndAppliesOneAdjustmentAfterPostgresqlProvesRollback() throws Exception {
        PostgreSqlClient database = PostgreSqlTestWorker.fixture();
        String date = unusedDate();
        String suffix = UUID.randomUUID().toString().replace("-", "");
        String attempts = "dex_pg_attempts_" + suffix;
        String check = "dex_pg_check_" + suffix;
        completed(write(database, "create sequence " + attempts));
        completed(write(database, "create function " + check + "() returns trigger language plpgsql as $body$ begin "
                + "if nextval('" + attempts + "') = 1 then raise sqlstate '40001'; end if; "
                + "return null; end; $body$"));
        completed(write(database, "create constraint trigger " + check + " after insert or update on refund_daily_totals "
                + "deferrable initially deferred for each row when (new.refund_date = date '" + date + "') "
                + "execute function " + check + "()"));
        try {
            FlowResult result = PostgreSqlTestWorker.run(directory,
                    new AddToDailyTotalFlow(database.executeStatementNonIdempotent()),
                    new AddToDailyTotalFlow.Adjustment(date, "17.30"));
            assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
            StatementExecution confirmed = result.getSingleOutput(StatementExecution.class);
            assertEquals(1, confirmed.rowsAffected);
            assertEquals("17.30", confirmed.rows.get(0).get("total_usd").asText());
            assertEquals("17.30", dailyTotal(database, date));
            assertEquals("2", scalar(database, "select last_value as value from " + attempts).asText());
        } finally {
            completed(write(database, "drop trigger " + check + " on refund_daily_totals"));
            completed(write(database, "drop function " + check + "()"));
            completed(write(database, "drop sequence " + attempts));
        }
    }

    private static String dailyTotal(PostgreSqlClient client, String date) throws Exception {
        return scalar(client, "select total_usd as value from refund_daily_totals where refund_date = $1",
                TextNode.valueOf(date)).asText();
    }

    private static String unusedDate() {
        return LocalDate.of(6000, 1, 1).plusDays(ThreadLocalRandom.current().nextInt(900000)).toString();
    }

    private static void verifyRelayFixture() {
        assertEquals("127.0.0.1", QueryRowsTest.setting("HOST"));
        assertEquals("disable", QueryRowsTest.setting("SSL_MODE"));
    }
}
