// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.postgresql;

import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.QueryDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import java.sql.SQLException;
import java.util.Collections;
import org.postgresql.core.NativeQuery;

final class QueryRowsOperation implements Query<QueryRowsInput, RowSet> {
    private static final String OPERATION = "query";
    private static final QueryDefinition DEFINITION = PostgreSqlClient.definition(OPERATION, QueryDefinition.class);
    private final PostgreSqlClient client;

    QueryRowsOperation(PostgreSqlClient client) {
        this.client = client;
    }

    @Override public QueryDefinition definition() { return DEFINITION; }

    @Override public QueryAttempt<RowSet> invoke(Call call, QueryRowsInput input) throws InterruptedException {
        BoundStatement statement;
        NativeQuery nativeQuery;
        try {
            if (input == null) throw new IllegalArgumentException("PostgreSQL query input is required");
            statement = new BoundStatement(input.statement, input.parameters);
            nativeQuery = statement.nativeQuery(true);
        } catch (IllegalArgumentException invalid) {
            return failed(call, null, defect(invalid.getMessage()));
        }
        try (PostgreSqlSession session = client.open(call)) {
            try {
                RowSet rows = session.query(nativeQuery, statement.values);
                Receipt receipt = receipt(call, session, "");
                if (!rows.truncated) return QueryAttempt.branch("completed", rows, receipt);
                return QueryAttempt.branch("truncated", rows, receipt,
                        new Failure(FailureKind.RESPONSE_TOO_LARGE, "postgresql", OPERATION,
                                "PostgreSQL statement exceeded maxRows or maxResponseBytes"));
            } catch (SQLException unavailable) {
                return failed(call, session, PostgreSqlFailure.fromSql(unavailable, false));
            } catch (IllegalArgumentException invalid) {
                return failed(call, session, defect(invalid.getMessage()));
            } catch (PostgreSqlFailure rejected) {
                return failed(call, session, rejected);
            }
        } catch (PostgreSqlFailure rejected) {
            return failed(call, null, rejected);
        }
    }

    static Receipt receipt(Call call, PostgreSqlSession session, String state) {
        Receipt.Builder receipt = Receipt.newBuilder().callId(call.getId()).provider("postgresql")
                .idempotencyKey(call.getIdempotencyKey()).observedAt(Rfc3339NanoTimestamp.now());
        if (session != null) {
            receipt.putMetadata("backendPid", Integer.toUnsignedString(session.backendPid()));
            String version = session.serverVersion();
            if (version != null && version.matches("[ -~]{1,128}")) receipt.putMetadata("serverVersion", version);
        }
        if (!state.isEmpty()) receipt.putMetadata("sqlState", state);
        return receipt.build();
    }

    private static QueryAttempt<RowSet> failed(Call call, PostgreSqlSession session, PostgreSqlFailure cause) {
        Failure failure = cause.sdkFailure(OPERATION);
        if (cause.branch == null) return QueryAttempt.retry(failure);
        return QueryAttempt.branch(cause.branch, new RowSet(Collections.emptyList(), Collections.emptyList(), false),
                receipt(call, session, cause.sqlState), failure);
    }

    private static PostgreSqlFailure defect(String message) {
        return new PostgreSqlFailure("defect", FailureKind.VALIDATION, message);
    }
}
