// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.postgresql;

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

/** Binds PostgreSQL settings and a call-time credential provider. Instances can be shared by workers. */
public final class PostgreSqlClient {
    private static final JsonNode DEFINITIONS = loadDefinitions();
    private final PostgreSqlConfig config;
    private final CredentialProvider<SecretString> passwords;

    /**
     * Bind non-secret settings and resolve the password before each operation.
     * @param config connection settings
     * @param passwords credential provider shared by calls
     */
    public PostgreSqlClient(PostgreSqlConfig config, CredentialProvider<SecretString> passwords) {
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
    public static PostgreSqlClient fromProject(LoadedProject project, String name) {
        ConnectionConfiguration connection = project.getConfiguration().getConnections().stream()
                .filter(entry -> "postgresql".equals(entry.getConnectorId()) && name.equals(entry.getConnectionName()))
                .findFirst().orElseThrow(() -> new IllegalArgumentException("PostgreSQL connection is missing"));
        if (!"postgresql".equals(connection.getProvider())) {
            throw new IllegalArgumentException("PostgreSQL connection provider differs");
        }
        return new PostgreSqlClient(PostgreSqlConfig.decode(connection.getConfiguration()),
                new ProjectCredentialProvider<>(project.getConnections(), new ConnectionKey("postgresql", name), fields -> {
                    JsonNode password = fields.get("password");
                    if (fields.size() != 1 || password == null || !password.isTextual()) {
                        throw new IllegalArgumentException("PostgreSQL password is missing");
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
     * Bind a transactional write whose SQL the application makes safe to repeat.
     * @return a reusable Mutation that retries an unknown COMMIT outcome
     */
    public Mutation<ExecuteStatementInput, StatementExecution> executeStatement() {
        return new ExecuteStatementOperation(this, ExecuteStatementOperation.EXECUTE);
    }

    /**
     * Bind a transactional write that must not repeat after an unknown COMMIT.
     * @return a reusable Mutation that requires a synchronous Dex Step with heartbeats
     */
    public Mutation<ExecuteStatementInput, StatementExecution> executeStatementNonIdempotent() {
        return new ExecuteStatementOperation(this, ExecuteStatementOperation.NON_IDEMPOTENT);
    }

    PostgreSqlSession open(Call call) throws InterruptedException {
        SecretString password;
        try {
            password = passwords.resolve(call);
        } catch (ObjectNotFoundException | RuntimeException missing) {
            throw credentialsUnavailable();
        } catch (IOException unavailable) {
            throw new PostgreSqlFailure(null, FailureKind.AVAILABILITY,
                    "PostgreSQL connection credentials are temporarily unavailable");
        }
        if (password == null || password.isEmpty()) throw credentialsUnavailable();
        try {
            return PostgreSqlSession.connect(config, password.reveal());
        } catch (SQLException failure) {
            throw PostgreSqlFailure.fromSql(failure, true);
        }
    }

    static <Definition> Definition definition(String operation, Class<Definition> type) {
        try {
            return PostgreSqlValues.JSON.treeToValue(DEFINITIONS.required(operation), type);
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid PostgreSQL operation definition", invalid);
        }
    }

    private static PostgreSqlFailure credentialsUnavailable() {
        return new PostgreSqlFailure("defect", FailureKind.AUTHENTICATION,
                "PostgreSQL connection credentials are unavailable");
    }

    private static JsonNode loadDefinitions() {
        String resource = "/META-INF/dex-connectors/postgresql/operation-definitions.json";
        try (InputStream input = PostgreSqlClient.class.getResourceAsStream(resource)) {
            if (input == null) throw new IllegalStateException("Missing PostgreSQL operation definitions");
            return PostgreSqlValues.JSON.readTree(input);
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid PostgreSQL operation definitions", invalid);
        }
    }
}
