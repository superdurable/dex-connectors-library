// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sqlserver;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.TextNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.SecretString;
import java.net.ServerSocket;
import java.time.Duration;
import java.util.Arrays;
import java.util.UUID;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

final class QueryRowsTest {
    @Test void validatesSingleStatementAndExactBindingsBeforeConnecting() throws Exception {
        SqlServerClient client = new SqlServerClient(new SqlServerConfig("localhost", "fixture", "fixture"),
                call -> { throw new AssertionError("invalid statement resolved credentials"); });
        for (String sql : Arrays.asList("", "SELECT 1; UPDATE x SET n=0", "SELECT 1 BEGIN TRANSACTION",
                "SELECT 1\nEXEC fixture", "SELECT 1/** unclosed", "SELECT @P1", "SELECT @p01",
                "SELECT 1, 'bad", "SELECT 1 /* nested /* comment */ still open")) {
            assertBranch(invoke(client, sql), "defect", FailureKind.VALIDATION);
        }
        assertBranch(invoke(client, "SELECT 1", TextNode.valueOf("unused")), "defect", FailureKind.VALIDATION);
        assertBranch(invoke(client, "SELECT @p2", TextNode.valueOf("first")), "defect", FailureKind.VALIDATION);
        assertBranch(invoke(client, "SELECT N'" + (char) 0 + "'"), "defect", FailureKind.VALIDATION);
    }

    @Test void refusesInvalidConnectionSettingsAndRetriesAnUnavailableServer() throws Exception {
        assertThrows(IllegalArgumentException.class, () -> new SqlServerConfig("db.example.test", 1433,
                "fixture", "fixture", SqlServerConfig.Encryption.DISABLE, Duration.ZERO, Duration.ZERO, 0, 0));
        assertThrows(IllegalArgumentException.class, () -> new SqlServerConfig("localhost\\instance", "fixture", "user"));
        assertThrows(IllegalArgumentException.class, () -> new SqlServerConfig("localhost", "fixture", "DOM\\user"));
        int port;
        try (ServerSocket vacant = new ServerSocket(0)) { port = vacant.getLocalPort(); }
        SqlServerClient client = new SqlServerClient(new SqlServerConfig("127.0.0.1", port,
                "fixture", "fixture", SqlServerConfig.Encryption.DISABLE, Duration.ofSeconds(1), Duration.ZERO, 0, 0),
                call -> new SecretString("fixture-private"));
        QueryAttempt<RowSet> attempt = invoke(client, "SELECT 1 AS value");
        assertTrue(attempt.isRetry());
        assertEquals(FailureKind.AVAILABILITY, attempt.getFailure().getKind());
        assertFalse(attempt.getFailure().getMessage().contains("fixture-private"));
    }

    @Tag("tds")
    @Test void executesTypedTdsRpcAndClassifiesTimeoutAndFailures() throws Exception {
        SqlServerClient client = fixture(Duration.ofMillis(500), 2, 1000, setting("PASSWORD"));
        QueryAttempt<RowSet> completed = invoke(client,
                "SELECT refund_id, amount_usd FROM dbo.refund_ledger WHERE order_id = @p1",
                TextNode.valueOf("sql-server-java-fixture"));
        RowSet rows = assertBranch(completed, "completed", null);
        assertEquals("9007199254740993", rows.rows.get(0).get("refund_id").textValue());
        assertEquals("17.30", rows.rows.get(0).get("amount_usd").textValue());
        assertEquals("BIGINT", rows.columns.get(0).typeName);
        assertTrue(completed.getReceipt().getMetadata().containsKey("processId"));
        RowSet capped = assertBranch(invoke(client, "SELECT 1 AS fixture_rows"), "truncated", FailureKind.RESPONSE_TOO_LARGE);
        assertEquals(2, capped.rows.size());
        RowSet bytes = assertBranch(invoke(client, "SELECT 1 AS fixture_large"), "truncated", FailureKind.RESPONSE_TOO_LARGE);
        assertEquals("fits", bytes.rows.get(0).get("payload").textValue());
        assertEquals(1, bytes.rows.size());
        assertBranch(invoke(client, "SELECT 1 AS fixture_extra"), "invalidResponse", FailureKind.PROTOCOL);
        QueryAttempt<RowSet> missing = invoke(client, "SELECT 1 AS fixture_missing");
        assertBranch(missing, "providerRejected", FailureKind.NOT_FOUND);
        assertEquals("208", missing.getReceipt().getMetadata().get("errorNumber"));
        assertEquals("16", missing.getReceipt().getMetadata().get("errorSeverity"));
        assertFalse(missing.getFailure().getMessage().contains("synthetic provider diagnostic"));
        QueryAttempt<RowSet> conflict = invoke(client, "SELECT 1 AS fixture_deadlock");
        assertTrue(conflict.isRetry());
        assertEquals(FailureKind.CONFLICT, conflict.getFailure().getKind());
        assertBranch(invoke(client, "SELECT 1 AS fixture_delay"), "providerRejected", FailureKind.AVAILABILITY);
        assertBranch(invoke(fixture(Duration.ofSeconds(2), 2, 1000, "wrong-fixture-password"), "SELECT 1 AS value"),
                "providerRejected", FailureKind.AUTHENTICATION);
    }

    @Tag("sql-server")
    @Test void readsBoundValuesAndServerTypesOnNativeSqlServer() throws Exception {
        SqlServerClient client = fixture(Duration.ofSeconds(3), 2, 1024, setting("PASSWORD"));
        RowSet rows = assertBranch(invoke(client,
                "SELECT @p1 AS label, @p1 AS again, CAST(9007199254740993 AS BIGINT) AS large_value,"
                    + "CAST(17.300 AS DECIMAL(12,3)) AS exact, CAST(1 AS BIT) AS flag,"
                    + "CAST('2026-12-01 12:01:02.1200000' AS DATETIME2) AS moment,"
                    + "CAST(0x00FF AS VARBINARY(2)) AS bytes",
                TextNode.valueOf("O'Reilly; --")), "completed", null);
        assertEquals("O'Reilly; --", rows.rows.get(0).get("label").textValue());
        assertEquals("O'Reilly; --", rows.rows.get(0).get("again").textValue());
        assertEquals("9007199254740993", rows.rows.get(0).get("large_value").textValue());
        assertEquals("17.300", rows.rows.get(0).get("exact").textValue());
        assertTrue(rows.rows.get(0).get("flag").booleanValue());
        assertEquals("2026-12-01T12:01:02.12", rows.rows.get(0).get("moment").textValue());
        assertEquals("AP8=", rows.rows.get(0).get("bytes").textValue());
        assertBranch(invoke(client, "SELECT 1 AS n UNION ALL SELECT 2 UNION ALL SELECT 3"),
                "truncated", FailureKind.RESPONSE_TOO_LARGE);
        assertBranch(invoke(client, "SELECT REPLICATE(CAST(N'x' AS NVARCHAR(MAX)), 10000) AS payload"),
                "truncated", FailureKind.RESPONSE_TOO_LARGE);
        assertBranch(invoke(client, "SELECT 1 AS same, 2 AS same"), "defect", FailureKind.VALIDATION);
        assertBranch(invoke(client, "SELECT * FROM dbo.fixed_missing_java_connector_test"),
                "providerRejected", FailureKind.NOT_FOUND);
    }

    static String setting(String name) {
        String value = System.getenv("SQLSERVER_CONNECTOR_TEST_" + name);
        if (value == null) throw new IllegalStateException("Missing SQLSERVER_CONNECTOR_TEST_" + name);
        return value;
    }

    private static SqlServerClient fixture(Duration timeout, int maxRows, int maxBytes, String password) {
        SqlServerConfig config = new SqlServerConfig(setting("HOST"), Integer.parseInt(setting("PORT")),
                setting("DATABASE"), setting("USER"), SqlServerConfig.Encryption.parse(setting("ENCRYPT")),
                Duration.ofSeconds(3), timeout, maxRows, maxBytes);
        return new SqlServerClient(config, call -> new SecretString(password));
    }

    private static QueryAttempt<RowSet> invoke(SqlServerClient client, String statement, JsonNode... parameters)
            throws Exception {
        Call call = Call.create(CallId.of(UUID.randomUUID().toString()),
                new ConnectionRef("microsoft-sql-server", "microsoft-sql-server"),
                client.queryRows().definition().getOperation(), null, 1);
        return client.queryRows().invoke(call, new QueryRowsInput(statement, Arrays.asList(parameters)));
    }

    private static RowSet assertBranch(QueryAttempt<RowSet> attempt, String branch, FailureKind kind) {
        assertFalse(attempt.isRetry(), () -> String.valueOf(attempt.getFailure()));
        assertEquals(branch, attempt.getBranch(), () -> String.valueOf(attempt.getFailure()));
        assertEquals(kind, attempt.getFailure() == null ? null : attempt.getFailure().getKind());
        return attempt.getValue();
    }
}
