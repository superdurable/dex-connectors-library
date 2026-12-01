// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sqlserver;

import com.microsoft.sqlserver.jdbc.SQLServerDataSource;
import io.superdurable.dexconnectors.sdk.FailureKind;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.security.GeneralSecurityException;
import java.security.KeyStore;
import java.security.cert.Certificate;
import java.security.cert.CertificateFactory;
import java.sql.CallableStatement;
import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.Collection;
import java.util.UUID;
import java.util.concurrent.ScheduledFuture;
import java.util.concurrent.ScheduledThreadPoolExecutor;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;

final class SqlServerSession implements AutoCloseable {
    private static final String SETTINGS = "SET LANGUAGE us_english; SET DATEFORMAT ymd; SET XACT_ABORT ON; "
            + "SET NOCOUNT OFF; SET IMPLICIT_TRANSACTIONS OFF; SET ANSI_NULLS ON; SET ANSI_PADDING ON; "
            + "SET ANSI_WARNINGS ON; SET ARITHABORT ON; SET CONCAT_NULL_YIELDS_NULL ON; SET QUOTED_IDENTIFIER ON; "
            + "SET NUMERIC_ROUNDABORT OFF; SET TEXTSIZE 2147483647; SET TRANSACTION ISOLATION LEVEL READ COMMITTED; ";
    private static final ScheduledThreadPoolExecutor ATTENTIONS = attentionExecutor();
    private final Connection connection;
    private final SqlServerConfig config;
    private String processId;
    private String serverVersion;

    static SqlServerSession connect(SqlServerConfig config, String password) throws SQLException {
        SQLServerDataSource source = new SQLServerDataSource();
        source.setServerName(config.host);
        source.setPortNumber(config.port);
        source.setDatabaseName(config.database);
        source.setApplicationName("dex-sql-server-connector");
        source.setLoginTimeout(SqlServerConfig.timeoutSeconds(config.connectTimeout));
        source.setSocketTimeout((int) Math.min(Integer.MAX_VALUE,
                SqlServerConfig.timeoutMillis(config.statementTimeout) + 5000L));
        source.setConnectRetryCount(0);
        source.setResponseBuffering("adaptive");
        source.setCancelQueryTimeout(2);
        source.setSSLProtocol("TLSv1.2");
        source.setEncrypt(config.encrypt == SqlServerConfig.Encryption.STRICT ? "strict"
                : config.encrypt == SqlServerConfig.Encryption.DISABLE ? "false" : "true");
        source.setTrustServerCertificate(config.encrypt == SqlServerConfig.Encryption.TRUST_SERVER_CERTIFICATE
                || config.encrypt == SqlServerConfig.Encryption.DISABLE);
        Path trustStore = null;
        try {
            if (config.encrypt == SqlServerConfig.Encryption.MANDATORY || config.encrypt == SqlServerConfig.Encryption.STRICT) {
                trustStore = setTrustStore(source);
            }
            return new SqlServerSession(source.getConnection(config.user, password), config);
        } finally {
            deleteTrustStore(trustStore);
        }
    }

    private SqlServerSession(Connection connection, SqlServerConfig config) {
        this.connection = connection;
        this.config = config;
    }

    RowSet query(BoundStatement statement) throws SQLException {
        configure();
        try (Statement begin = connection.createStatement()) {
            begin.execute("BEGIN TRANSACTION");
        }

        CallableStatement request = connection.prepareCall(statement.procedure());
        AtomicBoolean timedOut = new AtomicBoolean();
        ScheduledFuture<?> attention = null;
        try {
            statement.bind(request);
            attention = ATTENTIONS.schedule(() -> cancel(request, timedOut),
                    SqlServerConfig.timeoutMillis(config.statementTimeout), TimeUnit.MILLISECONDS);
            if (!advanceToRows(request, request.execute())) {
                throw new IllegalArgumentException("SQL Server query requires one result set");
            }
            RowSet rows = SqlServerValues.read(request.getResultSet(), config);
            if (rows.truncated) {
                abort();
            } else {
                if (advanceToRows(request, request.getMoreResults())) throw SqlServerFailure.invalidResponse();
                request.close();
            }
            if (timedOut.get()) throw timeout();
            return rows;
        } catch (SQLException | RuntimeException failed) {
            abort();
            if (timedOut.get()) throw timeout();
            throw failed;
        } finally {
            if (attention != null) attention.cancel(false);
        }
    }

    String processId() { return processId; }

    String serverVersion() { return serverVersion; }

    @Override public void close() {
        try {
            connection.close();
        } catch (SQLException ignored) {
            // Ending the session rolls back its pending transaction.
        }
    }

    private void configure() throws SQLException {
        String settings = SETTINGS + "SET LOCK_TIMEOUT " + SqlServerConfig.timeoutMillis(config.statementTimeout)
                + "; SELECT @@SPID, CAST(SERVERPROPERTY('ProductVersion') AS nvarchar(128))";
        try (Statement statement = connection.createStatement()) {
            if (!advanceToRows(statement, statement.execute(settings))) throw SqlServerFailure.invalidResponse();
            try (ResultSet identity = statement.getResultSet()) {
                if (!identity.next()) throw SqlServerFailure.invalidResponse();
                String process = identity.getString(1);
                String version = identity.getString(2);
                if (process == null || !process.matches("[0-9]{1,10}") || version == null || identity.next()) {
                    throw SqlServerFailure.invalidResponse();
                }
                processId = process;
                serverVersion = version;
            }
        }
    }

    private static boolean advanceToRows(Statement statement, boolean hasRows) throws SQLException {
        while (!hasRows && statement.getUpdateCount() != -1) hasRows = statement.getMoreResults();
        return hasRows;
    }

    private void abort() {
        try {
            connection.abort(Runnable::run);
        } catch (SQLException ignored) {
            // The owner closes the connection even when immediate abort fails.
        }
    }

    private static SqlServerFailure timeout() {
        return new SqlServerFailure("providerRejected", FailureKind.AVAILABILITY,
                "SQL Server statement exceeded statementTimeout");
    }

    private static void cancel(Statement statement, AtomicBoolean timedOut) {
        timedOut.set(true);
        try {
            statement.cancel();
        } catch (SQLException ignored) {
            // The socket timeout bounds cleanup when the server cannot accept attention.
        }
    }

    private static ScheduledThreadPoolExecutor attentionExecutor() {
        ScheduledThreadPoolExecutor executor = new ScheduledThreadPoolExecutor(1, task -> {
            Thread thread = new Thread(task, "sql-server-statement-deadline");
            thread.setDaemon(true);
            return thread;
        });
        executor.setRemoveOnCancelPolicy(true);
        return executor;
    }

    private static Path setTrustStore(SQLServerDataSource source) {
        String pem = System.getenv("SQLSERVER_SSL_CA");
        if (pem == null || pem.isEmpty()) return null;
        Path output = null;
        try (InputStream input = Files.newInputStream(Paths.get(pem))) {
            Collection<? extends Certificate> roots = CertificateFactory.getInstance("X.509").generateCertificates(input);
            if (roots.isEmpty()) throw new GeneralSecurityException("No certificates");
            KeyStore store = KeyStore.getInstance("JKS");
            char[] password = UUID.randomUUID().toString().toCharArray();
            store.load(null, password);
            int index = 0;
            for (Certificate root : roots) store.setCertificateEntry("ca-" + index++, root);
            output = Files.createTempFile("dex-sqlserver-trust-", ".jks");
            try (OutputStream file = Files.newOutputStream(output)) {
                store.store(file, password);
            }
            source.setTrustStore(output.toString());
            source.setTrustStoreType("JKS");
            source.setTrustStorePassword(new String(password));
            return output;
        } catch (GeneralSecurityException | IOException | IllegalArgumentException invalid) {
            deleteTrustStore(output);
            throw new SqlServerFailure("defect", FailureKind.VALIDATION,
                    "SQLSERVER_SSL_CA does not name a readable PEM certificate bundle");
        }
    }

    private static void deleteTrustStore(Path path) {
        if (path == null) return;
        try {
            Files.deleteIfExists(path);
        } catch (IOException unavailable) {
            // The file contains public roots only; retry cleanup at process exit.
            path.toFile().deleteOnExit();
        }
    }
}
