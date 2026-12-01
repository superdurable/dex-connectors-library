// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mysql;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.IntNode;
import com.fasterxml.jackson.databind.node.TextNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.ConnectorOperations;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.MutationResult;
import java.sql.SQLException;
import java.util.Arrays;
import java.util.UUID;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

final class ExecuteStatementTest {
    @Test void validatesLocalInputBeforeResolvingCredentials() throws Exception {
        MySqlClient client = new MySqlClient(new MySqlConfig("localhost", "fixture", "fixture"),
                call -> { throw new AssertionError("invalid statement resolved credentials"); });
        Mutation<ExecuteStatementInput, StatementExecution> write = client.executeStatement();
        for (String statement : Arrays.asList("SELECT 1", "COMMIT", "/*M! UPDATE example SET n=1 */",
                "TRUNCATE TABLE example", "LOAD DATA LOCAL INFILE 'data' INTO TABLE example")) {
            assertEquals("defect", execute(write, statement, 0, null).getBranch());
        }
        assertEquals("defect", execute(write, "INSERT INTO example VALUES (?)", 2, null).getBranch());
        assertEquals("defect", execute(write, "INSERT INTO example VALUES (1)", 0, -1L).getBranch());
    }

    @Test void classifiesCommitProofSeparatelyFromLostConfirmation() {
        assertTrue(MySqlFailure.provesRollback(new SQLException("testing", "40001", 1213)));
        assertTrue(MySqlFailure.provesRollback(new SQLException("testing", "23000", 1062)));
        assertFalse(MySqlFailure.provesRollback(new SQLException("testing", "08000")));
        assertFalse(MySqlFailure.provesRollback(new SQLException("testing", "HY000", 1180)));
        assertEquals(FailureKind.TRANSPORT,
                MySqlFailure.commitUnknown(new SQLException("testing", "08000", 1220)).kind);
    }

    @Tag("mysql")
    @Test void commitsRepeatSafeWritesAndRollsBackOnLimitsOrRejection() throws Exception {
        MySqlTestWorker.initializeLedger();
        MySqlClient client = MySqlTestWorker.fixture();
        Mutation<ExecuteStatementInput, StatementExecution> write = client.executeStatement();
        String order = "java-mysql-native-" + UUID.randomUUID();
        String key = UUID.randomUUID().toString();
        ExecuteStatementInput insert = new ExecuteStatementInput(
                "INSERT INTO refund_ledger (order_id, amount_usd, idempotency_key) VALUES (?, ?, ?) "
                        + "ON DUPLICATE KEY UPDATE refund_id=LAST_INSERT_ID(refund_id)",
                Arrays.asList(TextNode.valueOf(order), TextNode.valueOf("91.40")), 3, 1L);
        Call call = call(write, key);
        MutationResult<StatementExecution> first = ConnectorOperations.runMutation(write, call, insert);
        assertEquals("completed", first.getBranch(), () -> String.valueOf(first.getFailure()));
        assertEquals(1, first.getValue().rowsAffected);
        assertTrue(Long.parseUnsignedLong(first.getValue().lastInsertId) > 0);
        assertEquals(0, first.getValue().warningCount);
        assertTrue(first.getValue().rows.isEmpty());
        assertEquals(key, first.getReceipt().getIdempotencyKey());
        MutationResult<StatementExecution> replay = ConnectorOperations.runMutation(write, call, insert);
        assertEquals("completed", replay.getBranch(), () -> String.valueOf(replay.getFailure()));
        assertEquals(0, replay.getValue().rowsAffected);
        assertEquals(first.getValue().lastInsertId, replay.getValue().lastInsertId);
        assertEquals("limitExceeded", execute(write, "UPDATE refund_ledger SET amount_usd=? WHERE order_id=?",
                0, 0L, IntNode.valueOf(20), TextNode.valueOf(order)).getBranch());
        assertEquals("91.40", scalar("SELECT amount_usd AS value FROM refund_ledger WHERE order_id=?", order));
        assertEquals("providerRejected", execute(write,
                "INSERT INTO refund_ledger (order_id, amount_usd, idempotency_key) VALUES (?, ?, ?)",
                0, null, TextNode.valueOf(order), TextNode.valueOf("1.01"), TextNode.valueOf(key)).getBranch());
        assertEquals("defect", execute(write, "DELETE FROM refund_ledger WHERE order_id=?", 0, null).getBranch());
        assertEquals("1", scalar("SELECT COUNT(*) AS value FROM refund_ledger WHERE order_id=?", order));
    }

    @Tag("mariadb")
    @Test void returnsMariaDbRowsAndRollsBackWhenReturningExceedsLimits() throws Exception {
        MySqlTestWorker.initializeLedger();
        Mutation<ExecuteStatementInput, StatementExecution> write = MySqlTestWorker.fixture().executeStatement();
        String order = "java-mariadb-native-" + UUID.randomUUID();
        String insert = "INSERT INTO refund_ledger (order_id, amount_usd, idempotency_key) "
                + "VALUES (?, ?, ?) RETURNING refund_id, amount_usd";
        MutationAttempt<StatementExecution> completed = execute(write, insert, 0, 1L,
                TextNode.valueOf(order), TextNode.valueOf("90.10"), TextNode.valueOf(UUID.randomUUID().toString()));
        assertEquals("completed", completed.getBranch(), () -> String.valueOf(completed.getFailure()));
        assertEquals(1, completed.getValue().rowsAffected);
        assertEquals("UNSIGNED BIGINT", completed.getValue().columns.get(0).typeName);
        assertEquals("90.10", completed.getValue().rows.get(0).get("amount_usd").textValue());
        assertEquals("90.10", scalar("SELECT amount_usd AS value FROM refund_ledger WHERE order_id=?", order));

        MySqlConfig smallResult = new MySqlConfig(QueryRowsTest.setting("HOST"),
                Integer.parseInt(QueryRowsTest.setting("PORT")), QueryRowsTest.setting("DATABASE"),
                QueryRowsTest.setting("USER"), MySqlConfig.TlsMode.parse(QueryRowsTest.setting("SSL_MODE")),
                java.time.Duration.ZERO, java.time.Duration.ZERO, 1, 16);
        Mutation<ExecuteStatementInput, StatementExecution> bounded = new MySqlClient(smallResult,
                call -> new io.superdurable.dexconnectors.sdk.SecretString(QueryRowsTest.setting("PASSWORD")))
                .executeStatement();
        String overLimit = "java-mariadb-native-" + UUID.randomUUID();
        MutationAttempt<StatementExecution> rejected = execute(bounded, insert, 0, null,
                TextNode.valueOf(overLimit), TextNode.valueOf("90.10"), TextNode.valueOf(UUID.randomUUID().toString()));
        assertEquals("limitExceeded", rejected.getBranch(), () -> String.valueOf(rejected.getFailure()));
        assertEquals(FailureKind.RESPONSE_TOO_LARGE, rejected.getFailure().getKind());
        assertEquals("0", scalar("SELECT COUNT(*) AS value FROM refund_ledger WHERE order_id=?", overLimit));
    }

    static Call call(Mutation<ExecuteStatementInput, StatementExecution> operation, String key) {
        return Call.create(CallId.of(key), new ConnectionRef("mysql", "mysql"), operation.definition().getOperation(), null, 1);
    }

    static String scalar(String statement, String parameter) throws Exception {
        try (java.sql.Connection connection = QueryRowsTest.directConnection();
                java.sql.PreparedStatement query = connection.prepareStatement(statement)) {
            query.setString(1, parameter);
            try (java.sql.ResultSet rows = query.executeQuery()) {
                assertTrue(rows.next());
                return rows.getString("value");
            }
        }
    }

    private static MutationAttempt<StatementExecution> execute(Mutation<ExecuteStatementInput, StatementExecution> write,
            String statement, int keyPosition, Long limit, JsonNode... arguments) throws Exception {
        return write.invoke(call(write, UUID.randomUUID().toString()),
                new ExecuteStatementInput(statement, Arrays.asList(arguments), keyPosition, limit));
    }
}
