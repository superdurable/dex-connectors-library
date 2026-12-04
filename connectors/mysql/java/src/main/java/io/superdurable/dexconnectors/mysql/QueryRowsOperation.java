// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mysql;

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

final class QueryRowsOperation implements Query<QueryRowsInput, RowSet> {
    private static final String OPERATION = "query";
    private static final QueryDefinition DEFINITION = MySqlClient.definition(OPERATION, QueryDefinition.class);
    private final MySqlClient client;

    QueryRowsOperation(MySqlClient client) {
        this.client = client;
    }

    @Override public QueryDefinition definition() { return DEFINITION; }

    @Override public QueryAttempt<RowSet> invoke(Call call, QueryRowsInput input) throws InterruptedException {
        BoundStatement statement;
        try {
            if (input == null) throw new IllegalArgumentException("MySQL query input is required");
            statement = new BoundStatement(input.statement, input.parameters, false);
        } catch (IllegalArgumentException invalid) {
            return failed(call, null, defect(invalid.getMessage()));
        }
        try (MySqlSession session = client.open(call)) {
            try {
                RowSet rows = session.query(statement);
                Receipt receipt = receipt(call, session, null);
                if (!rows.truncated) return QueryAttempt.branch("completed", rows, receipt);
                return QueryAttempt.branch("truncated", rows, receipt,
                        new Failure(FailureKind.RESPONSE_TOO_LARGE, "mysql", OPERATION,
                                "MySQL statement exceeded maxRows or maxResponseBytes"));
            } catch (SQLException unavailable) {
                return failed(call, session, MySqlFailure.fromSql(unavailable, false));
            } catch (IllegalArgumentException invalid) {
                return failed(call, session, defect(invalid.getMessage()));
            } catch (MySqlFailure rejected) {
                return failed(call, session, rejected);
            }
        } catch (MySqlFailure rejected) {
            return failed(call, null, rejected);
        }
    }

    static Receipt receipt(Call call, MySqlSession session, MySqlFailure failure) {
        Receipt.Builder receipt = Receipt.newBuilder().callId(call.getId()).provider("mysql")
                .idempotencyKey(call.getIdempotencyKey()).observedAt(Rfc3339NanoTimestamp.now());
        if (session != null) {
            if (session.connectionId() != null) receipt.putMetadata("connectionId", session.connectionId());
            String version = session.serverVersion();
            if (version != null && version.matches("[ -~]{1,128}")) receipt.putMetadata("serverVersion", version);
        }
        if (failure != null) {
            if (!failure.sqlState.isEmpty()) receipt.putMetadata("sqlState", failure.sqlState);
            if (failure.errorNumber > 0) receipt.putMetadata("errorNumber", Integer.toString(failure.errorNumber));
        }
        return receipt.build();
    }

    private static QueryAttempt<RowSet> failed(Call call, MySqlSession session, MySqlFailure cause) {
        Failure failure = cause.sdkFailure(OPERATION);
        if (cause.branch == null) return QueryAttempt.retry(failure);
        return QueryAttempt.branch(cause.branch, new RowSet(Collections.emptyList(), Collections.emptyList(), false),
                receipt(call, session, cause), failure);
    }

    private static MySqlFailure defect(String message) {
        return new MySqlFailure("defect", FailureKind.VALIDATION, message);
    }
}
