// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sqlserver;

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
    private static final QueryDefinition DEFINITION = SqlServerClient.definition(OPERATION, QueryDefinition.class);
    private final SqlServerClient client;

    QueryRowsOperation(SqlServerClient client) {
        this.client = client;
    }

    @Override public QueryDefinition definition() { return DEFINITION; }

    @Override public QueryAttempt<RowSet> invoke(Call call, QueryRowsInput input) throws InterruptedException {
        BoundStatement statement;
        try {
            if (input == null) throw new IllegalArgumentException("SQL Server query input is required");
            statement = new BoundStatement(input.statement, input.parameters);
        } catch (IllegalArgumentException invalid) {
            return failed(call, null, defect(invalid.getMessage()));
        }
        try (SqlServerSession session = client.open(call)) {
            try {
                RowSet rows = session.query(statement);
                Receipt receipt = receipt(call, session, null);
                if (!rows.truncated) return QueryAttempt.branch("completed", rows, receipt);
                return QueryAttempt.branch("truncated", rows, receipt,
                        new Failure(FailureKind.RESPONSE_TOO_LARGE, "microsoft-sql-server", OPERATION,
                                "SQL Server statement exceeded maxRows or maxResponseBytes"));
            } catch (SQLException unavailable) {
                return failed(call, session, SqlServerFailure.fromSql(unavailable, false));
            } catch (IllegalArgumentException invalid) {
                return failed(call, session, defect(invalid.getMessage()));
            } catch (SqlServerFailure rejected) {
                return failed(call, session, rejected);
            }
        } catch (SqlServerFailure rejected) {
            return failed(call, null, rejected);
        }
    }

    static Receipt receipt(Call call, SqlServerSession session, SqlServerFailure failure) {
        Receipt.Builder receipt = Receipt.newBuilder().callId(call.getId()).provider("microsoft-sql-server")
                .idempotencyKey(call.getIdempotencyKey()).observedAt(Rfc3339NanoTimestamp.now());
        if (session != null) {
            if (session.processId() != null) receipt.putMetadata("processId", session.processId());
            String version = session.serverVersion();
            if (version != null && version.matches("[ -~]{1,128}")) receipt.putMetadata("serverVersion", version);
        }
        if (failure != null) {
            if (!failure.sqlState.isEmpty()) receipt.putMetadata("sqlState", failure.sqlState);
            if (failure.errorNumber > 0) {
                receipt.putMetadata("errorNumber", Integer.toString(failure.errorNumber));
                receipt.putMetadata("errorState", Integer.toString(failure.errorState));
                receipt.putMetadata("errorSeverity", Integer.toString(failure.errorSeverity));
            }
        }
        return receipt.build();
    }

    private static QueryAttempt<RowSet> failed(Call call, SqlServerSession session, SqlServerFailure cause) {
        Failure failure = cause.sdkFailure(OPERATION);
        if (cause.branch == null) return QueryAttempt.retry(failure);
        return QueryAttempt.branch(cause.branch, new RowSet(Collections.emptyList(), Collections.emptyList(), false),
                receipt(call, session, cause), failure);
    }

    private static SqlServerFailure defect(String message) {
        return new SqlServerFailure("defect", FailureKind.VALIDATION, message);
    }
}
