// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mysql;

import io.superdurable.dexconnectors.sdk.FailureKind;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.ResultSetMetaData;
import java.sql.SQLException;
import java.sql.Statement;
import java.time.Duration;
import java.time.Instant;
import java.util.Collections;
import java.util.Locale;
import org.mariadb.jdbc.Configuration;
import org.mariadb.jdbc.Connection;
import org.mariadb.jdbc.HostAddress;
import org.mariadb.jdbc.NonRegisteringDriver;

final class MySqlSession implements AutoCloseable {
    private static final String SQL_MODE =
            "ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION";
    private final Connection connection;
    private final MySqlConfig config;
    private final long callDeadline;
    private String connectionId;
    private String serverVersion;

    static MySqlSession connect(MySqlConfig config, String password) throws SQLException {
        int connectMillis = MySqlConfig.timeoutMillis(config.connectTimeout);
        Configuration.Builder driver = driverDefaults()
                .database(config.database).user(config.user).password(password)
                .connectTimeout(connectMillis).socketTimeout(connectMillis)
                .sslMode(config.sslMode.driverMode).enabledSslProtocolSuites("TLSv1.2,TLSv1.3")
                .allowLocalInfile(false).allowMultiQueries(false).allowPublicKeyRetrieval(config.sslMode == MySqlConfig.TlsMode.DISABLED)
                .transactionReplay(false).useServerPrepStmts(true).cachePrepStmts(false)
                .connectionTimeZone("UTC").tinyInt1isBit(false).transformedBitIsBoolean(false).useAffectedRows(true)
                .maxAllowedPacket((17 << 20) + (64 << 10))
                .restrictedAuth("caching_sha2_password,mysql_native_password,client_ed25519")
                .connectionAttributes("program_name:dex-mysql-connector");
        driver.addresses(config.isSocket() ? HostAddress.localSocket(config.host)
                : HostAddress.from(config.host, config.port));

        if (config.sslMode == MySqlConfig.TlsMode.VERIFY_CA
                || config.sslMode == MySqlConfig.TlsMode.VERIFY_IDENTITY) {
            String roots = System.getenv("MYSQL_SSL_CA");
            if (roots != null && !roots.isEmpty()) {
                if (!Files.isReadable(Paths.get(roots))) {
                    throw new MySqlFailure("defect", FailureKind.VALIDATION,
                            "The MySQL Worker CA file is unreadable");
                }
                driver.serverSslCert(roots);
            }
        }
        return new MySqlSession(NonRegisteringDriver.connect(driver.build()), config);
    }

    static Configuration.Builder driverDefaults() throws SQLException {
        // URL parsing initializes storage for MariaDB's untyped driver options.
        return Configuration.parse("jdbc:mariadb://localhost", new java.util.Properties()).toBuilder();
    }

    private MySqlSession(Connection connection, MySqlConfig config) {
        this.connection = connection;
        this.config = config;
        this.callDeadline = System.nanoTime() + config.statementTimeout.plusSeconds(5).toNanos();
    }

    RowSet query(BoundStatement statement) throws SQLException {
        begin(true);
        return runStatement(prepare(statement), true);
    }

    StatementExecution write(BoundStatement statement, Long maxRowsAffected) throws SQLException {
        begin(false);
        PreparedStatement prepared = prepare(statement);
        RowSet rows = runStatement(prepared, false);
        if (rows.truncated) {
            throw new MySqlFailure("limitExceeded", FailureKind.RESPONSE_TOO_LARGE,
                    "MySQL rolled back because RETURNING rows exceeded maxRows or maxResponseBytes");
        }
        StatementExecution output = readStatementOutcome(rows);
        prepared.close();
        if (maxRowsAffected != null && output.rowsAffected > maxRowsAffected) {
            throw new MySqlFailure("limitExceeded", FailureKind.CONFLICT,
                    "MySQL rolled back because the statement exceeded maxRowsAffected");
        }
        return output;
    }

    CommitResult commit(Instant fenceDeadline) {
        Statement command;
        try {
            updateTimeout(fenceDeadline);
            command = connection.createStatement();
        } catch (SQLException failure) {
            return new CommitResult(new MySqlFailure(null, FailureKind.TRANSPORT,
                    "MySQL could not send COMMIT before the connection or deadline ended"), false);
        }
        try {
            command.execute("COMMIT");
        } catch (SQLException failure) {
            if (MySqlFailure.provesRollback(failure)) {
                return new CommitResult(MySqlFailure.fromSql(failure, false), false);
            }
            return new CommitResult(MySqlFailure.commitUnknown(failure), true);
        } finally {
            try {
                command.close();
            } catch (SQLException ignored) {
                // Closing a command does not change the acknowledged transaction outcome.
            }
        }
        return new CommitResult(null, false);
    }

    private void begin(boolean readOnly) throws SQLException {
        configureSession();
        executeControl(readOnly ? "START TRANSACTION READ ONLY" : "START TRANSACTION");
    }

    private PreparedStatement prepare(BoundStatement statement) throws SQLException {
        updateTimeout();
        PreparedStatement prepared = connection.prepareStatement(statement.sql);
        try {
            prepared.setFetchSize(1);
            statement.bind(prepared);
            return prepared;
        } catch (RuntimeException | SQLException failure) {
            abort();
            throw failure;
        }
    }

    private RowSet runStatement(PreparedStatement prepared, boolean readOnly) throws SQLException {
        try {
            updateTimeout();
            ResultSetMetaData metadata = prepared.getMetaData();
            RowSet rows;
            try {
                rows = prepared.execute()
                        ? MySqlValues.read(prepared.getResultSet(), config)
                        : new RowSet(Collections.emptyList(), Collections.emptyList(), false);
            } catch (SQLException unavailable) {
                if (!MySqlFailure.isOversizedReply(unavailable) || metadata == null) throw unavailable;
                rows = new RowSet(MySqlValues.columns(metadata), Collections.emptyList(), true);
            }
            if (rows.truncated) abort();
            else if (readOnly) prepared.close();
            return rows;
        } catch (RuntimeException | SQLException failure) {
            abort();
            throw failure;
        }
    }

    private StatementExecution readStatementOutcome(RowSet rows) throws SQLException {
        updateTimeout();
        try (Statement query = connection.createStatement();
                ResultSet result = query.executeQuery("SELECT ROW_COUNT(), LAST_INSERT_ID(), @@warning_count")) {
            if (!result.next()) throw MySqlFailure.invalidResponse();
            long affected = Long.parseLong(result.getString(1));
            String lastInsertId = Long.toUnsignedString(Long.parseUnsignedLong(result.getString(2)));
            long warnings = Long.parseLong(result.getString(3));
            if (affected < -1 || warnings < 0 || result.next()) throw MySqlFailure.invalidResponse();
            return new StatementExecution(affected < 0 ? rows.rows.size() : affected, lastInsertId, warnings,
                    rows.columns, rows.rows);
        } catch (NumberFormatException invalid) {
            throw MySqlFailure.invalidResponse();
        }
    }

    String connectionId() { return connectionId; }

    String serverVersion() { return serverVersion; }

    @Override public void close() {
        try {
            connection.close();
        } catch (SQLException ignored) {
            // Closing the connection rolls back any pending transaction.
        }
    }

    private void configureSession() throws SQLException {
        updateTimeout();
        try (Statement query = connection.createStatement();
                ResultSet identity = query.executeQuery("SELECT CONNECTION_ID(), VERSION()")) {
            if (!identity.next()) throw MySqlFailure.invalidResponse();
            connectionId = identity.getString(1);
            serverVersion = identity.getString(2);
            if (connectionId == null || !connectionId.matches("[0-9]{1,20}") || serverVersion == null) {
                throw MySqlFailure.invalidResponse();
            }
        }
        int lockSeconds = MySqlConfig.timeoutSeconds(config.statementTimeout);
        String timeout = serverVersion.toLowerCase(Locale.ROOT).contains("mariadb")
                ? "max_statement_time = " + String.format(Locale.ROOT, "%.6f", config.statementTimeout.toNanos() / 1e9)
                : "max_execution_time = " + MySqlConfig.timeoutMillis(config.statementTimeout);
        executeControl("SET SESSION time_zone = '+00:00', sql_mode = '" + SQL_MODE + "', wait_timeout = 30, "
                + "innodb_lock_wait_timeout = " + lockSeconds + ", lock_wait_timeout = " + lockSeconds + ", " + timeout);
    }

    private void executeControl(String sql) throws SQLException {
        updateTimeout();
        try (Statement command = connection.createStatement()) {
            command.execute(sql);
        }
    }

    private void updateTimeout() throws SQLException {
        updateTimeout(null);
    }

    private void updateTimeout(Instant fenceDeadline) throws SQLException {
        long nanos = callDeadline - System.nanoTime();
        if (fenceDeadline != null) nanos = Math.min(nanos, Duration.between(Instant.now(), fenceDeadline).toNanos());
        if (nanos <= 0) throw new SQLException("MySQL call deadline passed", "08006");
        int millis = (int) Math.min(Integer.MAX_VALUE, (nanos + 999_999) / 1_000_000);
        connection.setNetworkTimeout(Runnable::run, millis);
    }

    private void abort() {
        try {
            connection.abort(Runnable::run);
        } catch (SQLException ignored) {
            // Closing the session still releases the server transaction.
        }
    }
    static final class CommitResult {
        final MySqlFailure failure;
        final boolean unknown;

        CommitResult(MySqlFailure failure, boolean unknown) {
            this.failure = failure;
            this.unknown = unknown;
        }
    }
}
