// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sqlserver;

import com.microsoft.sqlserver.jdbc.SQLServerError;
import com.microsoft.sqlserver.jdbc.SQLServerException;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import java.net.UnknownHostException;
import java.sql.SQLException;
import java.sql.SQLTimeoutException;
import javax.net.ssl.SSLException;

final class SqlServerFailure extends RuntimeException {
    private static final long serialVersionUID = 1L;
    final String branch;
    final FailureKind kind;
    final String sqlState;
    final int errorNumber;
    final int errorState;
    final int errorSeverity;

    SqlServerFailure(String branch, FailureKind kind, String message) {
        this(branch, kind, message, "", 0, 0, 0);
    }

    private SqlServerFailure(String branch, FailureKind kind, String message, String sqlState,
            int errorNumber, int errorState, int errorSeverity) {
        super(message);
        this.branch = branch;
        this.kind = kind;
        this.sqlState = sqlState;
        this.errorNumber = errorNumber;
        this.errorState = errorState;
        this.errorSeverity = errorSeverity;
    }

    Failure sdkFailure(String operation) {
        return new Failure(kind, "microsoft-sql-server", operation, getMessage());
    }

    static SqlServerFailure invalidResponse() {
        return new SqlServerFailure("invalidResponse", FailureKind.PROTOCOL,
                "SQL Server returned a value the connector could not decode");
    }

    static SqlServerFailure fromSql(SQLException error, boolean connecting) {
        String sqlState = error.getSQLState();
        String state = sqlState == null || !sqlState.matches("[A-Z0-9]{5}") ? "" : sqlState;
        SQLServerError server = error instanceof SQLServerException
                ? ((SQLServerException) error).getSQLServerError() : null;
        if (server != null) return fromServer(server, state);
        if (connecting) {
            for (Throwable cause = error.getCause(); cause != null; cause = cause.getCause()) {
                if (cause instanceof UnknownHostException) {
                    return new SqlServerFailure("providerRejected", FailureKind.NOT_FOUND,
                            "SQL Server host name does not resolve");
                }
                if (cause instanceof SSLException) {
                    return new SqlServerFailure("providerRejected", FailureKind.AUTHENTICATION,
                            "SQL Server certificate verification or TLS negotiation failed");
                }
            }
        }
        if (!connecting && (error instanceof SQLTimeoutException || "HYT00".equals(state) || "HY008".equals(state))) {
            return new SqlServerFailure("providerRejected", FailureKind.AVAILABILITY,
                    "SQL Server statement exceeded statementTimeout");
        }
        if (connecting) {
            return new SqlServerFailure(null, FailureKind.AVAILABILITY, "SQL Server did not connect in time");
        }
        if (state.startsWith("08")) {
            return new SqlServerFailure(null, FailureKind.TRANSPORT, "SQL Server disconnected during the statement");
        }
        return invalidResponse();
    }

    static SqlServerFailure fromCommit(SQLException error) {
        SQLServerError server = error instanceof SQLServerException
                ? ((SQLServerException) error).getSQLServerError() : null;
        if (server == null) return commitUnknown();
        int number = server.getErrorNumber();
        SqlServerFailure reported = fromSql(error, false);
        if (number == 1205 || number == 3902 || number == 3903) return reported;
        return new SqlServerFailure("uncertain", FailureKind.AVAILABILITY,
                "SQL Server did not confirm COMMIT", reported.sqlState, number, reported.errorState, reported.errorSeverity);
    }

    static SqlServerFailure commitUnknown() {
        return new SqlServerFailure("uncertain", FailureKind.TRANSPORT, "SQL Server did not confirm COMMIT");
    }

    private static SqlServerFailure fromServer(SQLServerError server, String state) {
        int number = server.getErrorNumber();
        int severity = server.getErrorSeverity();
        String branch = "providerRejected";
        FailureKind kind;
        if (oneOf(number, 1205, 1222, 3960, 3961)) {
            branch = null;
            kind = FailureKind.CONFLICT;
        } else if (oneOf(number, 615, 701, 926, 1101, 1105, 4221, 6005, 8628, 8645, 8651, 9002, 10922,
                10928, 10929, 10936, 18401, 40197, 40501, 40613, 49918, 49919, 49920)) {
            branch = null;
            kind = FailureKind.AVAILABILITY;
        } else if (oneOf(number, 18452, 18456, 18470, 18486, 18487, 18488, 40532, 40615)) {
            kind = FailureKind.AUTHENTICATION;
        } else if (oneOf(number, 229, 230, 262, 297, 916, 3906, 40617)) {
            kind = FailureKind.AUTHORIZATION;
        } else if (oneOf(number, 207, 208, 2812, 4060, 4064, 4104)) {
            kind = FailureKind.NOT_FOUND;
        } else if (oneOf(number, 3902, 3903, 515, 547, 2601, 2627)) {
            kind = FailureKind.CONFLICT;
        } else if (oneOf(number, 102, 137, 156, 241, 242, 245, 266, 334, 574, 2628, 8003, 8114, 8115, 8134, 8152)) {
            kind = FailureKind.VALIDATION;
        } else if (oneOf(number, 40544, 40549, 40550, 40551, 40552, 40553)) {
            kind = FailureKind.QUOTA_EXHAUSTED;
        } else if (severity >= 20) {
            branch = null;
            kind = FailureKind.TRANSPORT;
        } else {
            kind = FailureKind.PROVIDER_REJECTION;
        }
        return new SqlServerFailure(branch, kind, "SQL Server returned error " + number,
                state, number, server.getErrorState(), severity);
    }

    private static boolean oneOf(int number, int... candidates) {
        for (int candidate : candidates) if (number == candidate) return true;
        return false;
    }
}
