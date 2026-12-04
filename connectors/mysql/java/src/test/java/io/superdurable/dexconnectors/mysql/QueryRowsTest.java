// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mysql;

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
import java.sql.SQLException;
import java.time.Duration;
import java.util.Arrays;
import java.util.Map;
import java.util.UUID;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.mariadb.jdbc.Configuration;
import org.mariadb.jdbc.NonRegisteringDriver;

final class QueryRowsTest {
    @Test void rejectsDisallowedStatementsBeforeResolvingCredentials() throws Exception {
        MySqlClient client = new MySqlClient(new MySqlConfig("localhost", "fixture", "fixture"),
                call -> { throw new AssertionError("invalid statement resolved credentials"); });
        for (String sql : Arrays.asList("", "CREATE TABLE example (id INT)", "/*!80000 SELECT 1 */",
                "/*M! SELECT 1 */", "# comment\nINSERT INTO example VALUES (1)", "SELECT '\u0000'")) {
            assertBranch(invoke(client, sql), "defect", FailureKind.VALIDATION);
        }
        assertEquals("SELECT", BoundStatement.leadingKeyword("-- comment\n/* comment */ (select 1)"));
        assertThrows(IllegalArgumentException.class, () -> new MySqlConfig("mysql.example", 3306, "test", "test",
                MySqlConfig.TlsMode.DISABLED, Duration.ZERO, Duration.ZERO, 0, 0));
        assertThrows(IllegalArgumentException.class, () -> new MySqlConfig("localhost?sslmode=disabled", "test", "test"));
    }

    @Test void retriesUnavailableServerWithoutCredentialOrProviderText() throws Exception {
        int port;
        try (ServerSocket vacant = new ServerSocket(0)) { port = vacant.getLocalPort(); }
        MySqlClient client = new MySqlClient(new MySqlConfig("127.0.0.1", port, "fixture", "fixture",
                MySqlConfig.TlsMode.DISABLED, Duration.ofSeconds(1), Duration.ZERO, 0, 0),
                call -> new SecretString("fixture-private"));
        QueryAttempt<RowSet> attempt = invoke(client, "SELECT 1");
        assertTrue(attempt.isRetry());
        assertEquals(FailureKind.AVAILABILITY, attempt.getFailure().getKind());
        assertFalse(attempt.getFailure().getMessage().contains("fixture-private"));

        MySqlFailure deadlock = MySqlFailure.fromSql(new SQLException("fixture-private", "40001", 1213), false);
        assertNull(deadlock.branch);
        assertEquals(FailureKind.CONFLICT, deadlock.kind);
        assertFalse(deadlock.getMessage().contains("fixture-private"));
    }

    @Tag("mysql")
    @Test void preservesNativeValuesAndBoundsRows() throws Exception {
        MySqlClient client = fixture(setting("PASSWORD"), 2, 1000, Duration.ofSeconds(3));
        RowSet result = assertBranch(invoke(client, "SELECT ? AS message, "
                + "CAST(18446744073709551615 AS UNSIGNED) AS large_value, "
                + "CAST(17.300 AS DECIMAL(12,3)) AS exact, NULL AS absent, "
                + "UNHEX('00FF') AS binary_value, CAST('2026-12-01 04:05:00.120000' AS DATETIME(6)) AS moment",
                TextNode.valueOf("quote '; -- and ?")), "completed", null);
        Map<String, JsonNode> row = result.rows.get(0);
        assertEquals("quote '; -- and ?", row.get("message").textValue());
        assertEquals("18446744073709551615", row.get("large_value").textValue());
        assertEquals("17.300", row.get("exact").textValue());
        assertNull(row.get("absent").textValue());
        assertEquals("AP8=", row.get("binary_value").textValue());
        assertEquals("2026-12-01T04:05:00.12", row.get("moment").textValue());
        assertEquals("UNSIGNED BIGINT", result.columns.get(1).typeName);
        assertEquals("DECIMAL", result.columns.get(2).typeName);

        assertTrue(assertBranch(invoke(client, "SELECT 1 AS n WHERE FALSE"), "completed", null).rows.isEmpty());
        RowSet capped = assertBranch(invoke(client, "SELECT 1 AS n UNION ALL SELECT 2 UNION ALL SELECT 3"),
                "truncated", FailureKind.RESPONSE_TOO_LARGE);
        assertEquals(2, capped.rows.size());
        assertTrue(capped.truncated);
        RowSet oversized = assertBranch(invoke(client,
                "SELECT 'fits' AS value_text UNION ALL SELECT REPEAT('a', 70000)"),
                "truncated", FailureKind.RESPONSE_TOO_LARGE);
        assertEquals("fits", oversized.rows.get(0).get("value_text").textValue());
        assertEquals(1, oversized.rows.size());
        RowSet oversizedPacket = assertBranch(invoke(client, "SELECT REPEAT('a', 18000000) AS value_text"),
                "truncated", FailureKind.RESPONSE_TOO_LARGE);
        assertTrue(oversizedPacket.rows.isEmpty());
        assertEquals("value_text", oversizedPacket.columns.get(0).name);
    }

    @Tag("mysql")
    @Test void classifiesNativeRefusalsAndReadOnlySession() throws Exception {
        MySqlClient client = fixture(setting("PASSWORD"), 2, 1000, Duration.ofMillis(250));
        assertBranch(invoke(client, "SELECT 1 AS same, 2 AS same"), "defect", FailureKind.VALIDATION);
        assertBranch(invoke(client, "SELECT ?"), "defect", FailureKind.VALIDATION);
        assertBranch(invoke(client, "SELECT * FROM fixed_missing_java_connector_test"),
                "providerRejected", FailureKind.NOT_FOUND);
        MySqlClient denied = fixture("wrong-test-password", 2, 1000, Duration.ofSeconds(3));
        assertBranch(invoke(denied, "SELECT 1"), "providerRejected", FailureKind.AUTHENTICATION);
        RowSet session = assertBranch(invoke(client, "SELECT @@session.time_zone AS zone,"
                + " @@session.lock_wait_timeout AS lock_seconds"), "completed", null);
        assertEquals("+00:00", session.rows.get(0).get("zone").asText());
        assertEquals("1", session.rows.get(0).get("lock_seconds").asText());

        try (java.sql.Connection database = directConnection(); java.sql.Statement schema = database.createStatement()) {
            schema.execute("CREATE TABLE IF NOT EXISTS java_mysql_read_only_test (value_int INT) ENGINE=InnoDB");
        }
        assertBranch(invoke(client, "WITH source AS (SELECT 1) UPDATE java_mysql_read_only_test "
                        + "SET value_int=2"),
                "providerRejected", FailureKind.AUTHORIZATION);
        assertBranch(invoke(client, "SELECT 1; SELECT 2"), "providerRejected", FailureKind.VALIDATION);
        assertBranch(invoke(client, "SELECT SLEEP(2) AS delay_result FROM (SELECT 1 AS n UNION ALL SELECT 2) AS two_rows"),
                "providerRejected", FailureKind.AVAILABILITY);
    }

    static java.sql.Connection directConnection() throws SQLException {
        Configuration.Builder settings = MySqlSession.driverDefaults()
                .addresses(org.mariadb.jdbc.HostAddress.from(setting("HOST"), Integer.parseInt(setting("PORT"))))
                .database(setting("DATABASE")).user(setting("USER")).password(setting("PASSWORD"))
                .sslMode(MySqlConfig.TlsMode.parse(setting("SSL_MODE")).driverMode)
                .allowPublicKeyRetrieval("disabled".equals(setting("SSL_MODE")));
        String roots = System.getenv("MYSQL_SSL_CA");
        if (roots != null && setting("SSL_MODE").startsWith("verify-")) settings.serverSslCert(roots);
        return NonRegisteringDriver.connect(settings.build());
    }

    static String setting(String suffix) {
        String value = System.getenv("MYSQL_CONNECTOR_TEST_" + suffix);
        if (value == null) throw new IllegalStateException("Missing MYSQL_CONNECTOR_TEST_" + suffix);
        return value;
    }

    private static MySqlClient fixture(String password, int rows, int bytes, Duration timeout) {
        MySqlConfig config = new MySqlConfig(setting("HOST"), Integer.parseInt(setting("PORT")), setting("DATABASE"),
                setting("USER"), MySqlConfig.TlsMode.parse(setting("SSL_MODE")), Duration.ZERO, timeout, rows, bytes);
        return new MySqlClient(config, call -> new SecretString(password));
    }

    private static QueryAttempt<RowSet> invoke(MySqlClient client, String statement, JsonNode... values) throws Exception {
        Call call = Call.create(CallId.of(UUID.randomUUID().toString()), new ConnectionRef("mysql", "mysql"),
                client.queryRows().definition().getOperation(), null, 1);
        return client.queryRows().invoke(call, new QueryRowsInput(statement, Arrays.asList(values)));
    }

    private static RowSet assertBranch(QueryAttempt<RowSet> attempt, String branch, FailureKind kind) {
        assertFalse(attempt.isRetry(), () -> String.valueOf(attempt.getFailure()));
        assertEquals(branch, attempt.getBranch(), () -> String.valueOf(attempt.getFailure()));
        if (kind != null) assertEquals(kind, attempt.getFailure().getKind());
        return attempt.getValue();
    }
}
