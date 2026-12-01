// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mysql;

import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import java.net.UnknownHostException;
import java.sql.SQLException;
import java.sql.SQLTimeoutException;
import javax.net.ssl.SSLException;
import org.mariadb.jdbc.export.MaxAllowedPacketException;

final class MySqlFailure extends RuntimeException {
    private static final long serialVersionUID = 1L;
    final String branch;
    final FailureKind kind;
    final String sqlState;
    final int errorNumber;

    MySqlFailure(String branch, FailureKind kind, String message) {
        this(branch, kind, message, "", 0);
    }

    private MySqlFailure(String branch, FailureKind kind, String message, String state, int number) {
        super(message);
        this.branch = branch;
        this.kind = kind;
        this.sqlState = state;
        this.errorNumber = number;
    }

    Failure sdkFailure(String operation) {
        return new Failure(kind, "mysql", operation, getMessage());
    }

    static boolean provesRollback(SQLException error) {
        String state = error.getSQLState();
        return isConflict(error.getErrorCode(), state == null ? "" : state)
                || state != null && state.startsWith("23");
    }

    static MySqlFailure commitUnknown(SQLException failure) {
        String state = failure == null ? "" : validState(failure);
        int number = failure == null ? 0 : failure.getErrorCode();
        FailureKind kind = number <= 0 || state.startsWith("08")
                ? FailureKind.TRANSPORT : FailureKind.AVAILABILITY;
        return new MySqlFailure(null, kind, "MySQL did not confirm the COMMIT outcome", state, number);
    }

    static MySqlFailure invalidResponse() {
        return new MySqlFailure("invalidResponse", FailureKind.PROTOCOL,
                "MySQL returned a response the connector could not decode");
    }

    static MySqlFailure fromSql(SQLException error, boolean connecting) {
        String state = validState(error);
        int number = error.getErrorCode();
        if (number <= 0 && connecting) {
            for (Throwable cause = error.getCause(); cause != null; cause = cause.getCause()) {
                if (cause instanceof UnknownHostException) {
                    return new MySqlFailure("providerRejected", FailureKind.NOT_FOUND, "MySQL host name does not resolve");
                }
                if (cause instanceof SSLException) {
                    return new MySqlFailure("providerRejected", FailureKind.AUTHENTICATION,
                            "MySQL certificate verification or TLS negotiation failed");
                }
            }
            String detail = error.getMessage();
            if (detail != null && (detail.contains("does not support SSL") || detail.contains("doesn't support SSL"))) {
                return new MySqlFailure("providerRejected", FailureKind.PROVIDER_REJECTION,
                        "MySQL server does not offer the configured TLS");
            }
            if (detail != null && detail.contains("restrictedAuth")) {
                return new MySqlFailure("providerRejected", FailureKind.AUTHENTICATION,
                        "MySQL account requires a disabled authentication plugin");
            }
            return new MySqlFailure(null, FailureKind.AVAILABILITY, "MySQL did not connect in time");
        }
        if (packetLimit(error) != null) {
            return isOversizedReply(error)
                    ? new MySqlFailure("invalidResponse", FailureKind.RESPONSE_TOO_LARGE, "MySQL reply exceeds the packet bound")
                    : new MySqlFailure("defect", FailureKind.VALIDATION, "MySQL statement exceeds the packet bound");
        }
        String description = "MySQL returned error " + number;
        if (!state.isEmpty()) description += " (SQLSTATE " + state + ")";
        String branch = "providerRejected";
        FailureKind kind = FailureKind.PROVIDER_REJECTION;
        if (isConflict(number, state)) {
            branch = null;
            kind = FailureKind.CONFLICT;
        } else if (oneOf(number, 1021, 1037, 1040, 1041, 1053, 1158, 1159, 1160, 1161, 1203, 1615, 1637, 1927, 4031)) {
            branch = null;
            kind = FailureKind.AVAILABILITY;
        } else if (number == 1226) {
            kind = FailureKind.QUOTA_EXHAUSTED;
        } else if (state.startsWith("28") || oneOf(number, 1045, 1129, 1130, 1251, 1698, 1820, 1862, 3118, 3159, 4151)) {
            kind = FailureKind.AUTHENTICATION;
        } else if (state.startsWith("08") || error instanceof SQLTimeoutException && number <= 0) {
            branch = null;
            kind = FailureKind.TRANSPORT;
        } else if ("25006".equals(state) || oneOf(number, 1044, 1142, 1143, 1227, 1290, 1370, 1792, 1836)) {
            kind = FailureKind.AUTHORIZATION;
        } else if (state.startsWith("42S") || oneOf(number, 1049, 1054, 1109, 1146, 1305)) {
            kind = FailureKind.NOT_FOUND;
        } else if (state.startsWith("23") || oneOf(number, 3819, 4025)) {
            kind = FailureKind.CONFLICT;
        } else if (oneOf(number, 1317, 1969, 3024)) {
            kind = FailureKind.AVAILABILITY;
        } else if (state.startsWith("22") || state.startsWith("42") || state.startsWith("0A")
                || oneOf(number, 1235, 1295, 1366)) {
            kind = FailureKind.VALIDATION;
        } else if (number <= 0) {
            return invalidResponse();
        }
        if (oneOf(number, 1317, 1969, 3024)) description += "; the statement exceeded statementTimeout or was interrupted";
        return new MySqlFailure(branch, kind, description, state, number);
    }

    private static String validState(SQLException error) {
        String state = error.getSQLState();
        return state != null && state.matches("[A-Z0-9]{5}") ? state : "";
    }

    static boolean isOversizedReply(SQLException error) {
        MaxAllowedPacketException limit = packetLimit(error);
        return limit != null && limit.getMessage() != null && limit.getMessage().startsWith("received packet size");
    }

    private static MaxAllowedPacketException packetLimit(SQLException error) {
        for (Throwable cause = error.getCause(); cause != null; cause = cause.getCause()) {
            if (cause instanceof MaxAllowedPacketException) return (MaxAllowedPacketException) cause;
        }
        return null;
    }

    private static boolean isConflict(int number, String state) {
        return number == 1205 || number == 1213 || state.equals("40001");
    }

    private static boolean oneOf(int number, int... candidates) {
        for (int candidate : candidates) if (candidate == number) return true;
        return false;
    }
}
