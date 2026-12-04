// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.postgresql;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.FailureKind;
import java.io.IOException;
import java.nio.file.Paths;
import java.sql.SQLException;
import java.sql.SQLWarning;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import org.postgresql.PGProperty;
import org.postgresql.core.BaseConnection;
import org.postgresql.core.Field;
import org.postgresql.core.NativeQuery;
import org.postgresql.core.Oid;
import org.postgresql.core.ParameterList;
import org.postgresql.core.Query;
import org.postgresql.core.QueryExecutor;
import org.postgresql.core.ResultCursor;
import org.postgresql.core.ResultHandlerBase;
import org.postgresql.core.Tuple;
import org.postgresql.ds.PGSimpleDataSource;
import org.postgresql.ssl.DefaultJavaSSLFactory;

final class PostgreSqlSession implements AutoCloseable {
    private static final int EXTENDED = QueryExecutor.QUERY_SUPPRESS_BEGIN | QueryExecutor.QUERY_NO_BINARY_TRANSFER;
    private final BaseConnection connection;
    private final QueryExecutor executor;
    private final PostgreSqlConfig config;
    private final long deadline;

    static PostgreSqlSession connect(PostgreSqlConfig config, String password) throws SQLException {
        PGSimpleDataSource source = new PGSimpleDataSource();
        boolean socket = config.host.startsWith("/");
        String host = socket ? "localhost" : config.host;
        source.setServerNames(new String[]{host.indexOf(':') >= 0 ? "[" + host + "]" : host});
        source.setPortNumbers(new int[]{config.port});
        source.setDatabaseName(config.database);
        source.setConnectTimeout(PostgreSqlConfig.timeoutSeconds(config.connectTimeout));
        source.setLoginTimeout(PostgreSqlConfig.timeoutSeconds(config.connectTimeout));
        source.setSslResponseTimeout(PostgreSqlConfig.timeoutMillis(config.connectTimeout));
        source.setSocketTimeout(PostgreSqlConfig.timeoutSeconds(config.connectTimeout));
        source.setGssEncMode("disable");
        source.setLogServerErrorDetail(false);
        source.setApplicationName("dex-postgresql-connector");
        source.setBinaryTransfer(false);
        source.setProperty(PGProperty.MAX_RESULT_BUFFER, Integer.toString(config.maxResponseBytes + (64 << 10)));
        source.setSslMode(socket ? "disable" : config.sslMode.wire);
        source.setSslCert("");
        source.setSslKey("");
        if (socket) {
            source.setProperty(PGProperty.SOCKET_FACTORY, "org.newsclub.net.unix.AFUNIXSocketFactory$FactoryArg");
            source.setProperty(PGProperty.SOCKET_FACTORY_ARG,
                    Paths.get(config.host, ".s.PGSQL." + config.port).toString());
        } else if (config.sslMode == PostgreSqlConfig.TlsMode.VERIFY_CA
                || config.sslMode == PostgreSqlConfig.TlsMode.VERIFY_FULL) {
            String ca = System.getenv("PGSSLROOTCERT");
            if (ca == null || ca.isEmpty()) source.setSslfactory(DefaultJavaSSLFactory.class.getName());
            else source.setSslRootCert(ca);
        }
        return new PostgreSqlSession((BaseConnection) source.getConnection(config.user, password), config);
    }

    private PostgreSqlSession(BaseConnection connection, PostgreSqlConfig config) {
        this.connection = connection;
        this.executor = connection.getQueryExecutor();
        this.config = config;
        this.deadline = System.nanoTime() + config.statementTimeout.plusSeconds(5).toNanos();
    }

    RowSet query(NativeQuery statement, List<String> values) throws SQLException {
        return runStatement(statement, values, true).rows;
    }

    StatementExecution write(NativeQuery statement, List<String> values, Long maxRowsAffected) throws SQLException {
        StatementRead result = runStatement(statement, values, false);
        if (result.rows.truncated) {
            throw new PostgreSqlFailure("limitExceeded", FailureKind.RESPONSE_TOO_LARGE,
                    "PostgreSQL rolled back because RETURNING rows exceeded maxRows or maxResponseBytes");
        }
        if (result.command.isEmpty()) throw PostgreSqlFailure.invalidResponse();
        if (maxRowsAffected != null && result.count > maxRowsAffected) {
            throw new PostgreSqlFailure("limitExceeded", FailureKind.CONFLICT,
                    "PostgreSQL rolled back because the statement exceeded maxRowsAffected");
        }
        return new StatementExecution(result.command.replaceFirst("(?: [0-9]+)+$", ""), result.count,
                result.rows.columns, result.rows.rows);
    }

    CommitResult commit(Instant fenceDeadline) {
        Result result = new Result();
        try {
            if (connection.isClosed()) return commitNotSent();
            updateNetworkTimeout(fenceDeadline);
        } catch (SQLException unavailable) {
            return commitNotSent();
        }
        Query commit;
        try {
            commit = executor.createSimpleQuery("COMMIT");
        } catch (SQLException unsupported) {
            return commitNotSent();
        }
        try {
            executor.execute(commit, null, result, 0, 0,
                    QueryExecutor.QUERY_SUPPRESS_BEGIN | QueryExecutor.QUERY_EXECUTE_AS_SIMPLE);
        } catch (SQLException failure) {
            if (!result.command.isEmpty()) return classifyCommitStatus(result.command);
            PostgreSqlFailure cause = PostgreSqlFailure.fromSql(failure, false);
            String state = cause.sqlState;
            if (!"40003".equals(state) && (state.startsWith("23") || state.startsWith("40"))) {
                return new CommitResult(cause, false);
            }
            return new CommitResult(PostgreSqlFailure.commitUnknown(state), true);
        } finally {
            commit.close();
        }
        return classifyCommitStatus(result.command);
    }

    private StatementRead runStatement(NativeQuery statement, List<String> values, boolean readOnly) throws SQLException {
        begin(readOnly);
        Query query = executor.wrap(Collections.singletonList(statement));
        try {
            ParameterList parameters = query.createParameterList();
            Result description = new Result();
            execute(query, parameters, description, EXTENDED | QueryExecutor.QUERY_DESCRIBE_ONLY, 0);
            List<RowSet.Column> columns = PostgreSqlValues.describe(description.fields);
            for (int index = 0; index < values.size(); index++) {
                String text = values.get(index);
                if (text == null) parameters.setNull(index + 1, Oid.UNSPECIFIED);
                else parameters.setStringParameter(index + 1, text, Oid.UNSPECIFIED);
            }
            return readRows(query, parameters, columns, readOnly);
        } finally {
            query.close();
        }
    }

    int backendPid() { return connection.getBackendPID(); }

    String serverVersion() { return connection.getParameterStatus("server_version"); }

    @Override public void close() {
        try {
            connection.close();
        } catch (SQLException ignored) {
            // A closing socket cannot change the already classified attempt.
        }
    }

    private void begin(boolean readOnly) throws SQLException {
        String sql = (readOnly ? "begin transaction read only" : "begin")
                + "; set local statement_timeout = " + PostgreSqlConfig.timeoutMillis(config.statementTimeout)
                + "; set local idle_in_transaction_session_timeout = 30000; set local timezone = 'UTC'"
                + "; set local datestyle = 'ISO, MDY'; set local intervalstyle = 'iso_8601'"
                + "; set local bytea_output = 'hex'; set local extra_float_digits = 3"
                + "; set local standard_conforming_strings = on";
        Query query = executor.createSimpleQuery(sql);
        try {
            execute(query, null, new Result(), QueryExecutor.QUERY_SUPPRESS_BEGIN | QueryExecutor.QUERY_EXECUTE_AS_SIMPLE, 0);
        } finally {
            query.close();
        }
    }

    private StatementRead readRows(Query query, ParameterList parameters, List<RowSet.Column> columns,
            boolean readOnly) throws SQLException {
        List<Map<String, JsonNode>> rows = new ArrayList<>();
        long bytes = 2;
        Result result = new Result();
        try {
            execute(query, parameters, result, EXTENDED | QueryExecutor.QUERY_FORWARD_CURSOR
                    | QueryExecutor.QUERY_BOTH_ROWS_AND_STATUS, readOnly ? 1 : config.maxRows + 1);
            while (true) {
                for (Tuple tuple : result.tuples) {
                    if (rows.size() == config.maxRows) return StatementRead.truncated(columns, rows);
                    Map<String, JsonNode> row = PostgreSqlValues.read(columns, tuple);
                    bytes += PostgreSqlValues.jsonSize(row) + 1;
                    if (bytes > config.maxResponseBytes) return StatementRead.truncated(columns, rows);
                    rows.add(row);
                }
                if (result.cursor == null) break;
                // PgJDBC exposes the command tag when the initial Execute completes.
                if (!readOnly) return StatementRead.truncated(columns, rows);
                ResultCursor cursor = result.cursor;
                result = new Result();
                updateNetworkTimeout(null);
                executor.fetch(cursor, result, 1, false);
            }
        } catch (SQLException error) {
            if (hitDriverBufferLimit(error)) return StatementRead.truncated(columns, rows);
            throw error;
        }
        return new StatementRead(new RowSet(columns, rows, false), result.command, result.count);
    }

    private void execute(Query query, ParameterList parameters, Result result, int flags, int fetch) throws SQLException {
        updateNetworkTimeout(null);
        executor.execute(query, parameters, result, 0, fetch, flags);
    }

    private void updateNetworkTimeout(Instant fenceDeadline) throws SQLException {
        long nanos = deadline - System.nanoTime();
        if (fenceDeadline != null) nanos = Math.min(nanos, Duration.between(Instant.now(), fenceDeadline).toNanos());
        if (nanos <= 0) throw new SQLException("PostgreSQL call deadline passed", "08006");
        int milliseconds = (int) Math.min(Integer.MAX_VALUE, (nanos + 999999) / 1000000);
        try {
            executor.setNetworkTimeout(milliseconds);
        } catch (IOException error) {
            throw new SQLException("PostgreSQL socket unavailable", "08006");
        }
    }

    private static CommitResult classifyCommitStatus(String status) {
        if ("COMMIT".equals(status)) return new CommitResult(null, false);
        if ("ROLLBACK".equals(status)) {
            return new CommitResult(new PostgreSqlFailure("providerRejected", FailureKind.PROVIDER_REJECTION,
                    "PostgreSQL rolled back the transaction at COMMIT"), false);
        }
        return new CommitResult(PostgreSqlFailure.commitUnknown(""), true);
    }

    private static CommitResult commitNotSent() {
        return new CommitResult(new PostgreSqlFailure(null, FailureKind.TRANSPORT,
                "PostgreSQL transport ended before COMMIT was sent"), false);
    }

    private static boolean hitDriverBufferLimit(SQLException error) {
        for (Throwable cause : error) {
            String message = cause.getMessage();
            if (cause instanceof SQLException && "08S01".equals(((SQLException) cause).getSQLState())
                    && message != null && message.startsWith("Result set exceeded maxResultBuffer limit.")) return true;
        }
        return false;
    }

    static final class CommitResult {
        final PostgreSqlFailure failure;
        final boolean unknown;

        CommitResult(PostgreSqlFailure failure, boolean unknown) {
            this.failure = failure;
            this.unknown = unknown;
        }
    }

    private static final class StatementRead {
        final RowSet rows;
        final String command;
        final long count;

        StatementRead(RowSet rows, String command, long count) {
            this.rows = rows;
            this.command = command;
            this.count = count;
        }

        static StatementRead truncated(List<RowSet.Column> columns, List<Map<String, JsonNode>> rows) {
            return new StatementRead(new RowSet(columns, rows, true), "", 0);
        }
    }

    private static final class Result extends ResultHandlerBase {
        Field[] fields = new Field[0];
        List<Tuple> tuples = Collections.emptyList();
        ResultCursor cursor;
        String command = "";
        long count;

        @Override public void handleCommandStatus(String status, long updateCount, long insertOid) {
            this.command = status;
            this.count = Math.max(0, updateCount);
        }

        @Override public void handleWarning(SQLWarning warning) {
            // Notices may echo application data.
        }

        @Override public void handleResultRows(Query query, Field[] fields, List<Tuple> tuples, ResultCursor cursor) {
            this.fields = fields;
            this.tuples = tuples;
            this.cursor = cursor;
        }
    }
}
