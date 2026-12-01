// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.postgresql;

import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import java.net.UnknownHostException;
import java.sql.SQLException;
import javax.net.ssl.SSLHandshakeException;

final class PostgreSqlFailure extends RuntimeException {
    private static final long serialVersionUID = 1L;
    final String branch;
    final FailureKind kind;
    final String sqlState;

    PostgreSqlFailure(String branch, FailureKind kind, String message) {
        this(branch, kind, message, "");
    }

    private PostgreSqlFailure(String branch, FailureKind kind, String message, String state) {
        super(message);
        this.branch = branch;
        this.kind = kind;
        this.sqlState = state;
    }

    Failure sdkFailure(String operation) {
        return new Failure(kind, "postgresql", operation, getMessage());
    }

    static PostgreSqlFailure commitUnknown(String state) {
        if (state.isEmpty() || state.startsWith("08")) {
            return new PostgreSqlFailure(null, FailureKind.TRANSPORT,
                    "PostgreSQL disconnected during COMMIT and the outcome is unknown");
        }
        return new PostgreSqlFailure(null, FailureKind.AVAILABILITY,
                "PostgreSQL returned SQLSTATE " + state + " during COMMIT and the outcome is unknown", state);
    }

    static PostgreSqlFailure invalidResponse() {
        return new PostgreSqlFailure("invalidResponse", FailureKind.PROTOCOL,
                "PostgreSQL returned text the connector could not decode");
    }

    static PostgreSqlFailure fromSql(SQLException error, boolean connecting) {
        String state = error.getSQLState();
        if (state == null || !state.matches("[A-Z0-9]{5}")) state = "";
        if (connecting && (state.isEmpty() || state.startsWith("08"))) {
            for (Throwable cause = error.getCause(); cause != null; cause = cause.getCause()) {
                if (cause instanceof UnknownHostException) {
                    return new PostgreSqlFailure("providerRejected", FailureKind.NOT_FOUND,
                            "PostgreSQL host name does not resolve");
                }
                if (cause instanceof SSLHandshakeException) {
                    return new PostgreSqlFailure("providerRejected", FailureKind.AUTHENTICATION,
                            "PostgreSQL certificate verification or TLS negotiation failed");
                }
            }
            if (error.getMessage() != null && error.getMessage().contains("does not support SSL")) {
                return new PostgreSqlFailure("providerRejected", FailureKind.PROVIDER_REJECTION,
                        "PostgreSQL does not offer the required TLS");
            }
            return new PostgreSqlFailure(null, FailureKind.AVAILABILITY,
                    "PostgreSQL is unreachable or did not connect in time");
        }
        String branch = "providerRejected";
        FailureKind kind;
        switch (state) {
            case "40001": case "40P01": case "55P03":
                branch = null; kind = FailureKind.CONFLICT; break;
            case "57P01": case "57P02": case "57P03":
                branch = null; kind = FailureKind.AVAILABILITY; break;
            case "28000": case "28P01":
                kind = FailureKind.AUTHENTICATION; break;
            case "42501": case "25006":
                kind = FailureKind.AUTHORIZATION; break;
            case "3D000": case "3F000": case "42P01": case "42703": case "42704": case "42883":
                kind = FailureKind.NOT_FOUND; break;
            case "57014":
                kind = FailureKind.AVAILABILITY; break;
            default:
                if (state.startsWith("08") || state.isEmpty()) {
                    branch = null; kind = FailureKind.TRANSPORT;
                } else if (state.startsWith("53") || state.startsWith("58")) {
                    branch = null; kind = FailureKind.AVAILABILITY;
                } else if (state.startsWith("23")) {
                    kind = FailureKind.CONFLICT;
                } else if (state.startsWith("22") || state.startsWith("42") || state.startsWith("0A")) {
                    kind = FailureKind.VALIDATION;
                } else {
                    kind = FailureKind.PROVIDER_REJECTION;
                }
        }
        String message = state.isEmpty() ? "PostgreSQL connection ended before the statement completed"
                : "PostgreSQL returned SQLSTATE " + state;
        if ("57014".equals(state)) message += " when the statement exceeded statementTimeout or was canceled";
        return new PostgreSqlFailure(branch, kind, message, state);
    }
}
