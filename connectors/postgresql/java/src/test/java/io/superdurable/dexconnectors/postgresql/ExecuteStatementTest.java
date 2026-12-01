// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.postgresql;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.TextNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CallId;
import io.superdurable.dexconnectors.sdk.ConnectorOperations;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.MutationResult;
import io.superdurable.dexconnectors.sdk.OperationRef;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.RetryException;
import java.util.Collections;
import java.util.UUID;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

final class ExecuteStatementTest {
    @Test void rejectsInvalidWriteInputsBeforeCredentialsAreResolved() throws Exception {
        PostgreSqlClient client = new PostgreSqlClient(new PostgreSqlConfig("localhost", "test", "test"),
                call -> { throw new AssertionError("invalid input attempted to resolve credentials"); });
        rejected(write(client, new ExecuteStatementInput("select 1", null, 2, null), callId()),
                "defect", FailureKind.VALIDATION, null);
        rejected(write(client, new ExecuteStatementInput("select 1", null, 0, -1L), callId()),
                "defect", FailureKind.VALIDATION, null);
    }

    @Tag("postgresql")
    @Test void commitsBoundedWritesAndRollsBackOnLimitsOrCommitRejection() throws Exception {
        PostgreSqlClient client = QueryRowsTest.fixture(QueryRowsTest.setting("PASSWORD"));
        String table = "dex_java_" + UUID.randomUUID().toString().replace("-", "");
        completed(write(client, "create table " + table + " (entry uuid, amount numeric, "
                + "unique (entry) deferrable initially deferred)"));
        try {
            CallId id = callId();
            ExecuteStatementInput insert = new ExecuteStatementInput(
                    "insert into " + table + " values ($2, $1) returning entry, amount",
                    Collections.singletonList(TextNode.valueOf("12.300")), 2, 1L);
            MutationResult<StatementExecution> result = write(client, insert, id);
            StatementExecution output = completed(result);
            assertEquals("INSERT", output.command);
            assertEquals(1, output.rowsAffected);
            assertEquals(id.value(), result.getReceipt().getIdempotencyKey());
            assertEquals(id.value(), output.rows.get(0).get("entry").asText());
            assertEquals("12.300", output.rows.get(0).get("amount").asText());
            rejected(write(client, insert, id), "providerRejected", FailureKind.CONFLICT, "23505");

            rejected(write(client, new ExecuteStatementInput("update " + table + " set amount = 0",
                    null, 0, 0L), callId()), "limitExceeded", FailureKind.CONFLICT, null);
            rejected(write(client, "update " + table + " set amount = 0 returning repeat('ä', 40000) as large"),
                    "limitExceeded", FailureKind.RESPONSE_TOO_LARGE, null);
            assertEquals("12.300", scalar(client, "select amount as value from " + table).asText());

            StatementExecution inserted = completed(write(client, "insert into " + table
                    + " select NULL, 1 from generate_series(1,2) returning amount"));
            assertEquals(2, inserted.rows.size());
            assertEquals(2, inserted.rowsAffected);
            rejected(write(client, "insert into " + table + " select NULL, 0 from generate_series(1,3) returning amount"),
                    "limitExceeded", FailureKind.RESPONSE_TOO_LARGE, null);
            assertEquals("3", scalar(client, "select count(*) as value from " + table).asText());
            RetryException retry = assertThrows(RetryException.class,
                    () -> write(client, "do $$ begin raise sqlstate '40001'; end $$"));
            assertEquals(FailureKind.CONFLICT, retry.getFailure().getKind());
        } finally {
            completed(write(client, "drop table " + table));
        }
    }

    static MutationResult<StatementExecution> write(PostgreSqlClient client, String statement) throws Exception {
        return write(client, new ExecuteStatementInput(statement, null, 0, null), callId());
    }

    static StatementExecution completed(MutationResult<StatementExecution> result) {
        assertEquals("completed", result.getBranch(), () -> result.getFailure() == null
                ? "missing failure information" : result.getFailure().getMessage());
        return result.getValue();
    }

    static JsonNode scalar(PostgreSqlClient client, String statement, JsonNode... parameters) throws Exception {
        QueryAttempt<RowSet> result = QueryRowsTest.invoke(client, statement, parameters);
        assertEquals("completed", result.getBranch());
        return result.getValue().rows.get(0).get("value");
    }

    private static MutationResult<StatementExecution> write(PostgreSqlClient client, ExecuteStatementInput input,
            CallId id) throws Exception {
        Call call = Call.create(id, QueryRowsTest.CONNECTION, new OperationRef("postgresql", "execute"), null, 1);
        return ConnectorOperations.runMutation(client.executeStatement(), call, input);
    }

    private static CallId callId() { return CallId.of(UUID.randomUUID().toString()); }

    private static void rejected(MutationResult<StatementExecution> result, String branch, FailureKind kind, String state) {
        assertEquals(branch, result.getBranch(), () -> result.getFailure() == null
                ? "missing failure information" : result.getFailure().getMessage());
        assertEquals(kind, result.getFailure().getKind());
        assertEquals(state, result.getReceipt().getMetadata().get("sqlState"));
        assertEquals(0, result.getValue().rowsAffected);
        assertTrue(result.getValue().rows.isEmpty());
    }
}
