// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.postgresql;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.IntNode;
import com.fasterxml.jackson.databind.node.JsonNodeFactory;
import com.fasterxml.jackson.databind.node.TextNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.OperationRef;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.SecretString;
import java.net.ServerSocket;
import java.time.Duration;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

final class QueryRowsTest {
    static final ConnectionRef CONNECTION = new ConnectionRef("postgresql", "postgresql");

    @Test void validatesInputsBeforeConnection() throws Exception {
        PostgreSqlClient client = new PostgreSqlClient(
                new PostgreSqlConfig("localhost", "test", "test"),
                call -> { throw new AssertionError("invalid input attempted to resolve credentials"); });
        for (String sql : Arrays.asList("", "-- ignored\rcommit", ";; /* outer /* inner */ */ rollback",
                "select 'bad\u0000text'", "select $1::text", "COPY things TO STDOUT")) {
            branch(invoke(client, sql), "defect", FailureKind.VALIDATION, null);
        }
        branch(invoke(client, "select $1::text", TextNode.valueOf("bad\u0000text")),
                "defect", FailureKind.VALIDATION, null);
        assertThrows(IllegalArgumentException.class, () -> new PostgreSqlConfig("server.invalid",
                5432, "test", "test", PostgreSqlConfig.TlsMode.DISABLE, Duration.ZERO, Duration.ZERO, 0, 0));
        assertThrows(IllegalArgumentException.class, () -> new PostgreSqlConfig("localhost?sslmode=disable", "test", "test"));
    }

    @Test void preservesDecimalsThroughTheApplicationJsonCodec() throws Exception {
        ObjectMapper applicationCodec = new ObjectMapper();
        String exact = "3.1415926535897932384626";
        QueryRowsInput input = applicationCodec.readValue(
                "{\"statement\":\"select $1::jsonb\",\"parameters\":[{\"amount\":" + exact + "}]}", QueryRowsInput.class);
        assertEquals(exact, input.parameters.get(0).get("amount").asText());
        RowSet result = applicationCodec.readValue(
                "{\"columns\":[],\"rows\":[{\"amount\":" + exact + "}],\"truncated\":true}", RowSet.class);
        assertEquals(exact, result.rows.get(0).get("amount").asText());
        assertTrue(result.truncated);
    }

    @Test void retriesUnavailableDatabaseWithoutProviderDiagnostics() throws Exception {
        int port;
        try (ServerSocket vacant = new ServerSocket(0)) { port = vacant.getLocalPort(); }
        PostgreSqlConfig config = new PostgreSqlConfig("127.0.0.1", port, "test", "test",
                PostgreSqlConfig.TlsMode.DISABLE, Duration.ofSeconds(1), Duration.ZERO, 0, 0);
        QueryAttempt<RowSet> attempt = invoke(new PostgreSqlClient(config, call -> new SecretString("fixture-secret")),
                "select 1");
        assertTrue(attempt.isRetry());
        assertEquals(FailureKind.AVAILABILITY, attempt.getFailure().getKind());
        assertFalse(attempt.getFailure().getMessage().contains("fixture-secret"));
    }

    @Tag("postgresql")
    @Test void queriesUsingExactParametersAndClassifiesNativeResults() throws Exception {
        PostgreSqlClient client = fixture(setting("PASSWORD"));
        RowSet data = branch(invoke(client,
                "select $2::text as label, $1::int8 as large, $3::numeric as exact, $4::jsonb as doc, "
                        + "$5::int as missing, $6::bytea as bytes, $7::int + $7::int as repeated, "
                        + "'2026-11-30 12:00:00.12+00'::timestamptz as moment, array[1,2] as ids, "
                        + "$$literal $8 ?$$ as raw, $custom$literally $9$custom$ as tagged",
                TextNode.valueOf("9007199254740993"), TextNode.valueOf("O'Reilly; --"), TextNode.valueOf("120.300"),
                PostgreSqlValues.JSON.readTree("{\"large\": 9007199254740993, \"decimal\": 3.1415926535897932384626}"),
                JsonNodeFactory.instance.nullNode(), TextNode.valueOf("\\x00ff"), IntNode.valueOf(8)),
                "completed", null, null);
        assertEquals(20, data.columns.get(1).typeOid);
        assertEquals("numeric", data.columns.get(2).typeName);
        assertEquals("", data.columns.get(8).typeName);
        assertEquals(1007, data.columns.get(8).typeOid);
        Map<String, JsonNode> row = data.rows.get(0);
        assertEquals("O'Reilly; --", row.get("label").asText());
        assertEquals("9007199254740993", row.get("large").asText());
        assertEquals("120.300", row.get("exact").asText());
        assertEquals(9007199254740993L, row.get("doc").get("large").asLong());
        assertEquals("3.1415926535897932384626", row.get("doc").get("decimal").asText());
        assertTrue(row.get("missing").isNull());
        assertEquals("AP8=", row.get("bytes").asText());
        assertEquals(16, row.get("repeated").asInt());
        assertEquals("2026-11-30T12:00:00.12Z", row.get("moment").asText());
        assertEquals("{1,2}", row.get("ids").asText());
        assertEquals("literal $8 ?", row.get("raw").asText());
        assertEquals("literally $9", row.get("tagged").asText());

        RowSet empty = branch(invoke(client, "select 1 as item where false"), "completed", null, null);
        assertEquals("int4", empty.columns.get(0).typeName);
        assertTrue(empty.rows.isEmpty());
        RowSet limited = branch(invoke(client, "select generate_series(1,3) as item"),
                "truncated", FailureKind.RESPONSE_TOO_LARGE, null);
        assertTrue(limited.truncated);
        assertEquals(2, limited.rows.size());
        assertEquals(2, limited.rows.get(1).get("item").asInt());
        RowSet oversized = branch(invoke(client,
                "select case when n=1 then 'fits' else repeat('a', 70000) end as item from generate_series(1,2) n"),
                "truncated", FailureKind.RESPONSE_TOO_LARGE, null);
        assertEquals(1, oversized.rows.size());

        branch(invoke(client, "select 1 as duplicate, 2 as duplicate"), "defect", FailureKind.VALIDATION, null);
        branch(invoke(client, "select 1; select 2"), "providerRejected", FailureKind.VALIDATION, "42601");
        branch(invoke(client, "select * from dex_missing_table"), "providerRejected", FailureKind.NOT_FOUND, "42P01");
        branch(invoke(client, "create table dex_query_guard (id int)"), "providerRejected", FailureKind.AUTHORIZATION, "25006");
        branch(invoke(client, "select pg_sleep(1)"), "providerRejected", FailureKind.AVAILABILITY, "57014");
        QueryAttempt<RowSet> conflict = invoke(client, "do $$ begin raise sqlstate '40001'; end $$");
        assertTrue(conflict.isRetry());
        assertEquals(FailureKind.CONFLICT, conflict.getFailure().getKind());
        branch(invoke(fixture(setting("PASSWORD") + "-wrong"), "select 1"),
                "providerRejected", FailureKind.AUTHENTICATION, "28P01");

        RowSet tls = branch(invoke(client, "select ssl from pg_stat_ssl where pid = pg_backend_pid()"), "completed", null, null);
        assertEquals(!"disable".equals(setting("SSL_MODE")), tls.rows.get(0).get("ssl").asBoolean());
    }

    private static PostgreSqlClient fixture(String password) {
        return new PostgreSqlClient(new PostgreSqlConfig(setting("HOST"), Integer.parseInt(setting("PORT")),
                setting("DATABASE"), setting("USER"), PostgreSqlConfig.TlsMode.parse(setting("SSL_MODE")),
                Duration.ofSeconds(5), Duration.ofMillis(150), 2, 1024), call -> new SecretString(password));
    }

    static String setting(String name) {
        String value = System.getenv("POSTGRESQL_CONNECTOR_TEST_" + name);
        assertNotNull(value, "missing PostgreSQL fixture setting " + name);
        return value;
    }

    private static QueryAttempt<RowSet> invoke(PostgreSqlClient client, String sql, JsonNode... values) throws Exception {
        Call call = Call.create(CallId.of(UUID.randomUUID().toString()), CONNECTION,
                new OperationRef("postgresql", "query"), null, 1);
        return client.queryRows().invoke(call, new QueryRowsInput(sql, Arrays.asList(values)));
    }

    private static RowSet branch(QueryAttempt<RowSet> attempt, String branch, FailureKind kind, String state) {
        assertEquals(branch, attempt.getBranch(), () -> attempt.getFailure() == null
                ? "missing failure information" : attempt.getFailure().getMessage());
        assertEquals(kind, attempt.getFailure() == null ? null : attempt.getFailure().getKind());
        assertEquals(state, attempt.getReceipt().getMetadata().get("sqlState"));
        if ("completed".equals(branch) || "truncated".equals(branch)) {
            assertTrue(attempt.getReceipt().getMetadata().containsKey("backendPid"));
            assertTrue(attempt.getReceipt().getMetadata().containsKey("serverVersion"));
        }
        return attempt.getValue();
    }
}
