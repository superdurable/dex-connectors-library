// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sqlserver;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CredentialProvider;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionConfiguration;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionKey;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.projectconfig.ObjectNotFoundException;
import io.superdurable.dexconnectors.sdk.projectconfig.ProjectCredentialProvider;
import java.io.IOException;
import java.io.InputStream;
import java.sql.SQLException;
import java.util.Objects;

/** Binds SQL Server settings and a call-time credential provider. Instances can be shared by workers. */
public final class SqlServerClient {
    private static final JsonNode DEFINITIONS = loadDefinitions();
    private final SqlServerConfig config;
    private final CredentialProvider<SecretString> passwords;

    /**
     * Bind non-secret settings and resolve the password before each operation.
     * @param config connection settings
     * @param passwords credential provider shared by calls
     */
    public SqlServerClient(SqlServerConfig config, CredentialProvider<SecretString> passwords) {
        this.config = Objects.requireNonNull(config);
        this.passwords = Objects.requireNonNull(passwords);
    }

    /**
     * Bind an installed Dex project connection.
     * @param project loaded configuration and private credential store
     * @param name static connection name
     * @return client using the current project credential
     * @throws IllegalArgumentException if the saved configuration is missing or invalid
     */
    public static SqlServerClient fromProject(LoadedProject project, String name) {
        ConnectionConfiguration connection = project.getConfiguration().getConnections().stream()
                .filter(entry -> "microsoft-sql-server".equals(entry.getConnectorId()) && name.equals(entry.getConnectionName()))
                .findFirst().orElseThrow(() -> new IllegalArgumentException("SQL Server connection is missing"));
        if (!"microsoft-sql-server".equals(connection.getProvider())) {
            throw new IllegalArgumentException("SQL Server connection provider differs");
        }
        return new SqlServerClient(SqlServerConfig.decode(connection.getConfiguration()),
                new ProjectCredentialProvider<>(project.getConnections(), new ConnectionKey("microsoft-sql-server", name), fields -> {
                    JsonNode password = fields.get("password");
                    if (fields.size() != 1 || password == null || !password.isTextual()) {
                        throw new IllegalArgumentException("SQL Server password is missing");
                    }
                    return new SecretString(password.textValue());
                }));
    }

    /**
     * Bind the read-only query operation to this connection.
     * @return a reusable operation that opens a session for each call
     */
    public Query<QueryRowsInput, RowSet> queryRows() {
        return new QueryRowsOperation(this);
    }

    /**
     * Bind a transactional write the application has made repeat-safe.
     * @return a reusable operation that retries a lost COMMIT acknowledgement
     */
    public Mutation<ExecuteStatementInput, StatementExecution> executeStatement() {
        return new ExecuteStatementOperation(this, ExecuteStatementOperation.EXECUTE);
    }

    /**
     * Bind a transactional write guarded by a single-dispatch fence in a sync Step.
     * @return a reusable operation that selects uncertain if COMMIT may have reached the server
     */
    public Mutation<ExecuteStatementInput, StatementExecution> executeStatementNonIdempotent() {
        return new ExecuteStatementOperation(this, ExecuteStatementOperation.NON_IDEMPOTENT);
    }

    SqlServerSession open(Call call) throws InterruptedException {
        SecretString password;
        try {
            password = passwords.resolve(call);
        } catch (ObjectNotFoundException | RuntimeException missing) {
            throw credentialsUnavailable();
        } catch (IOException unavailable) {
            throw new SqlServerFailure(null, FailureKind.AVAILABILITY,
                    "SQL Server connection credentials are temporarily unavailable");
        }
        if (password == null || password.isEmpty()) throw credentialsUnavailable();
        try {
            return SqlServerSession.connect(config, password.reveal());
        } catch (SQLException failure) {
            throw SqlServerFailure.fromSql(failure, true);
        }
    }

    static <Definition> Definition definition(String operation, Class<Definition> type) {
        try {
            return SqlServerValues.JSON.treeToValue(DEFINITIONS.required(operation), type);
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid SQL Server operation definition", invalid);
        }
    }

    private static SqlServerFailure credentialsUnavailable() {
        return new SqlServerFailure("defect", FailureKind.AUTHENTICATION,
                "SQL Server connection credentials are unavailable");
    }

    private static JsonNode loadDefinitions() {
        String resource = "/META-INF/dex-connectors/microsoft/sql-server/operation-definitions.json";
        try (InputStream input = SqlServerClient.class.getResourceAsStream(resource)) {
            if (input == null) throw new IllegalStateException("Missing SQL Server operation definitions");
            return SqlServerValues.JSON.readTree(input);
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid SQL Server operation definitions", invalid);
        }
    }
}
