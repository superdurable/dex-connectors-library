// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mysql;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CredentialProvider;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.Mutation;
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

/** Binds MySQL settings and a call-time credential provider. Instances can be shared by workers. */
public final class MySqlClient {
    private static final JsonNode DEFINITIONS = loadDefinitions();
    private final MySqlConfig config;
    private final CredentialProvider<SecretString> passwords;

    /**
     * Bind non-secret settings and resolve the password before each operation.
     * @param config connection settings
     * @param passwords credential provider shared by calls
     */
    public MySqlClient(MySqlConfig config, CredentialProvider<SecretString> passwords) {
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
    public static MySqlClient fromProject(LoadedProject project, String name) {
        ConnectionConfiguration connection = project.getConfiguration().getConnections().stream()
                .filter(entry -> "mysql".equals(entry.getConnectorId()) && name.equals(entry.getConnectionName()))
                .findFirst().orElseThrow(() -> new IllegalArgumentException("MySQL connection is missing"));
        if (!"mysql".equals(connection.getProvider())) {
            throw new IllegalArgumentException("MySQL connection provider differs");
        }
        return new MySqlClient(MySqlConfig.decode(connection.getConfiguration()),
                new ProjectCredentialProvider<>(project.getConnections(), new ConnectionKey("mysql", name), fields -> {
                    JsonNode password = fields.get("password");
                    if (fields.size() != 1 || password == null || !password.isTextual()) {
                        throw new IllegalArgumentException("MySQL password is missing");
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
     * @return a Mutation that retries an unknown COMMIT outcome
     */
    public Mutation<ExecuteStatementInput, StatementExecution> executeStatement() {
        return new ExecuteStatementOperation(this, ExecuteStatementOperation.EXECUTE);
    }

    /**
     * Bind a transactional write that must not repeat after an unknown COMMIT.
     * @return a Mutation for synchronous Dex Steps with a durable COMMIT fence
     */
    public Mutation<ExecuteStatementInput, StatementExecution> executeStatementNonIdempotent() {
        return new ExecuteStatementOperation(this, ExecuteStatementOperation.NON_IDEMPOTENT);
    }

    MySqlSession open(Call call) throws InterruptedException {
        SecretString password;
        try {
            password = passwords.resolve(call);
        } catch (ObjectNotFoundException | RuntimeException missing) {
            throw credentialsUnavailable();
        } catch (IOException unavailable) {
            throw new MySqlFailure(null, FailureKind.AVAILABILITY,
                    "MySQL connection credentials are temporarily unavailable");
        }
        if (password == null || password.isEmpty()) throw credentialsUnavailable();
        try {
            return MySqlSession.connect(config, password.reveal());
        } catch (SQLException failure) {
            throw MySqlFailure.fromSql(failure, true);
        }
    }

    static <Definition> Definition definition(String operation, Class<Definition> type) {
        try {
            return MySqlValues.JSON.treeToValue(DEFINITIONS.required(operation), type);
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid MySQL operation definition", invalid);
        }
    }

    private static MySqlFailure credentialsUnavailable() {
        return new MySqlFailure("defect", FailureKind.AUTHENTICATION,
                "MySQL connection credentials are unavailable");
    }

    private static JsonNode loadDefinitions() {
        String resource = "/META-INF/dex-connectors/mysql/operation-definitions.json";
        try (InputStream input = MySqlClient.class.getResourceAsStream(resource)) {
            if (input == null) throw new IllegalStateException("Missing MySQL operation definitions");
            return MySqlValues.JSON.readTree(input);
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid MySQL operation definitions", invalid);
        }
    }
}
