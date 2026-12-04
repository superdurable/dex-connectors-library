// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mysql;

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

import static io.superdurable.dexconnectors.mysql.ExecuteStatementTest.scalar;
import static org.junit.jupiter.api.Assertions.*;

@Tag("dex-dev")
final class RefundWriteWorkerTest {
    @TempDir Path directory;

    @Test void retriesLostCommitOnARepeatSafeRefundWithoutDuplicatingIt() throws Exception {
        MySqlTestWorker.initializeLedger();
        try (CommitRelay relay = new CommitRelay(fixturePort(), CommitRelay.Fault.DROP_COMMIT_REPLY)) {
            MySqlClient proxied = MySqlTestWorker.fixture(relay.port(), "disabled");
            String order = "dex-java-lost-ack-" + UUID.randomUUID();
            FlowResult result = MySqlTestWorker.run(directory, new RecordRefundFlow(proxied.executeStatement()),
                    new RecordRefundFlow.Refund(order, "81.50"));
            assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
            StatementExecution confirmed = result.getSingleOutput(StatementExecution.class);
            assertEquals(0, confirmed.rowsAffected);
            relay.verifyFault();
            assertEquals(2, relay.sessions());
            assertEquals(2, relay.commits());
            assertEquals("1", scalar("SELECT COUNT(*) AS value FROM refund_ledger WHERE order_id = ?", order));
            assertEquals("81.50", scalar("SELECT amount_usd AS value FROM refund_ledger WHERE order_id = ?", order));
        }
    }

    @Test void retainsTheFencedCommitClaimAcrossARealDexRetry() throws Exception {
        MySqlTestWorker.initializeLedger();
        String date = unusedDate();
        try (CommitRelay relay = new CommitRelay(fixturePort(), CommitRelay.Fault.DROP_COMMIT_REPLY)) {
            MySqlClient proxied = MySqlTestWorker.fixture(relay.port(), "disabled");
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
            FlowResult result = MySqlTestWorker.run(directory, new AddToDailyTotalFlow(loseFirstResult),
                    new AddToDailyTotalFlow.Adjustment(date, "17.30"));
            assertEquals(FlowStatus.FAILED, result.getStatus());
            assertTrue(result.getErrorMessage().contains("Reconcile the daily total"), result.getErrorMessage());
            assertEquals(2, observedAttempts.get());
            assertEquals(1, relay.sessions());
            relay.verifyFault();
            assertEquals(1, relay.commits());
            assertEquals("17.30", dailyTotal(date));
        }
    }

    @Test void retriesAndAppliesOneAdjustmentAfterTheServerProvesRollback() throws Exception {
        MySqlTestWorker.initializeLedger();
        String date = unusedDate();
        try (CommitRelay relay = new CommitRelay(fixturePort(), CommitRelay.Fault.REJECT_AFTER_ROLLBACK)) {
            MySqlClient mysql = MySqlTestWorker.fixture(relay.port(), "disabled");
            FlowResult result = MySqlTestWorker.run(directory,
                    new AddToDailyTotalFlow(mysql.executeStatementNonIdempotent()),
                    new AddToDailyTotalFlow.Adjustment(date, "17.30"));
            assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
            assertEquals(1, result.getSingleOutput(StatementExecution.class).rowsAffected);
            relay.verifyFault();
            assertEquals(2, relay.sessions());
            assertEquals(2, relay.commits());
            assertEquals("17.30", dailyTotal(date));
        }
    }

    private static String dailyTotal(String date) throws Exception {
        return scalar("SELECT total_usd AS value FROM refund_daily_totals WHERE refund_date = ?", date);
    }

    private static String unusedDate() {
        return LocalDate.of(6000, 1, 1).plusDays(ThreadLocalRandom.current().nextInt(900000)).toString();
    }

    private static int fixturePort() {
        assertEquals("127.0.0.1", QueryRowsTest.setting("HOST"));
        return Integer.parseInt(QueryRowsTest.setting("PORT"));
    }
}
