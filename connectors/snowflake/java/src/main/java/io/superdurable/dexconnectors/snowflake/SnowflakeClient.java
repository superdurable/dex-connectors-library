// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.snowflake;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Snowflake SQL API client with an account-specific endpoint and per-attempt authorization. */
public final class SnowflakeClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private final CredentialProvider<SnowflakeCredentials> credentials;
    private final ProviderHttpTransport transport;
    private final String origin;
    private final String jwtAccount;
    final Clock clock;
    private final ObjectNode statementContext;
    final int maxRows;
    final int maxResponseBytes;

    ObjectNode statementRequest() {
        return statementContext.deepCopy();
    }

    /**
     * Bind an account identifier and a caller-owned transport and clock. Construction performs no
     * network requests.
     */
    public SnowflakeClient(
            String accountIdentifier,
            CredentialProvider<SnowflakeCredentials> credentials,
            ProviderHttpTransport transport,
            Clock clock) {
        this(accountIdentifier, credentials, transport, clock, JSON.createObjectNode());
    }

    SnowflakeClient(
            String accountIdentifier,
            CredentialProvider<SnowflakeCredentials> credentials,
            ProviderHttpTransport transport,
            Clock clock,
            ObjectNode settings) {
        maxRows = configuredLimit(settings, "maxRows", 1000);
        maxResponseBytes = configuredLimit(settings, "maxResponseBytes", 1 << 20);
        statementContext = JSON.createObjectNode();
        for (String field : Arrays.asList("warehouse", "role", "database", "schema")) {
            String value = settings.path(field).asText("");
            if (!value.isEmpty()) statementContext.put(field, value);
        }
        int timeout = settings.path("statementTimeoutSeconds").asInt();
        statementContext.put("timeout", timeout == 0 ? 3600 : timeout);
        statementContext.putObject("parameters").put("MULTI_STATEMENT_COUNT", "1");
        if (accountIdentifier == null || !accountIdentifier.matches("[A-Za-z0-9_.-]+"))
            throw new IllegalArgumentException("Invalid Snowflake account identifier");
        String identifier = accountIdentifier.toLowerCase(Locale.ROOT);
        String account = identifier.replaceFirst("\\.privatelink$", "");
        if (identifier.contains("snowflakecomputing.com")
                || !(account.matches("[a-z][a-z0-9]*-[a-z][a-z0-9_]*")
                        || account.matches("[a-z][a-z0-9]*(\\.[a-z0-9]+(-[a-z0-9]+)*){0,2}"))
                || identifier.length() + ".snowflakecomputing.com".length() > 253)
            throw new IllegalArgumentException("Invalid Snowflake account identifier");
        this.origin = "https://" + identifier + ".snowflakecomputing.com";
        this.jwtAccount = account.split("\\.")[0].toUpperCase(Locale.ROOT);
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.clock = Objects.requireNonNull(clock);
    }

    /** Bind a configured Dex connection with a twenty-second request timeout. */
    public static SnowflakeClient fromProject(LoadedProject project, String name) {
        return fromProject(
                project,
                name,
                new ProviderHttpClient(Duration.ofSeconds(20), AddressPolicy.PUBLIC_HTTPS));
    }

    static SnowflakeClient fromProject(
            LoadedProject project, String name, ProviderHttpTransport transport) {
        ConnectionConfiguration entry =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                e ->
                                        "snowflake".equals(e.getConnectorId())
                                                && name.equals(e.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "Snowflake connection is missing"));
        if (!"snowflake".equals(entry.getProvider()))
            throw new IllegalArgumentException("Snowflake connection provider differs");
        ObjectNode settings = entry.getConfiguration();
        settings.fields()
                .forEachRemaining(
                        field -> {
                            JsonNode value = field.getValue();
                            switch (field.getKey()) {
                                case "accountIdentifier":
                                    if (!value.isTextual())
                                        throw new IllegalArgumentException(
                                                "Invalid account identifier");
                                    break;
                                case "warehouse":
                                case "database":
                                case "role":
                                case "schema":
                                    if (!value.isTextual()
                                            || !(value.textValue().isEmpty()
                                                    || SnowflakeCredentials.validIdentifier(
                                                            value.textValue())))
                                        throw new IllegalArgumentException(
                                                "Invalid Snowflake SQL context");
                                    break;
                                case "maxRows":
                                case "maxResponseBytes":
                                case "statementTimeoutSeconds":
                                    long limit =
                                            field.getKey().equals("maxRows")
                                                    ? 100000
                                                    : field.getKey().equals("maxResponseBytes")
                                                            ? 16L << 20
                                                            : 604800;
                                    if (!value.isIntegralNumber()
                                            || !value.canConvertToLong()
                                            || value.longValue() < 0
                                            || value.longValue() > limit)
                                        throw new IllegalArgumentException(
                                                "Invalid Snowflake configuration limit");
                                    break;
                                default:
                                    throw new IllegalArgumentException(
                                            "Unknown Snowflake configuration field");
                            }
                        });
        return new SnowflakeClient(
                settings.path("accountIdentifier").asText(),
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("snowflake", name),
                        SnowflakeCredentials::decode),
                transport,
                Clock.systemUTC(),
                settings);
    }

    /** Submit one parameterized SQL statement for asynchronous execution. */
    public Mutation<SubmitStatementInput, StatementSubmission> submitStatement() {
        return new SubmitStatementOperation(this);
    }

    private static int configuredLimit(ObjectNode settings, String name, int fallback) {
        int configured = settings.path(name).asInt();
        return configured == 0 ? fallback : configured;
    }

    /** Read one partition without waiting for completion. */
    public Query<GetStatementResultInput, StatementResult> getStatementResult() {
        return new GetStatementResultOperation(this);
    }

    /** Bind cancellation of a previously submitted statement. */
    public Mutation<CancelStatementInput, StatementCancellation> cancelStatement() {
        return new CancelStatementOperation(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try (InputStream file =
                SnowflakeClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/snowflake/operation-definitions.json")) {
            return JSON.treeToValue(
                    JSON.readTree(Objects.requireNonNull(file)).required(name), type);
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Snowflake operation definition", invalid);
        }
    }

    ProviderHttpResponse send(Call call, String method, String path, byte[] body)
            throws IOException, InterruptedException {
        SnowflakeCredentials auth;
        try {
            auth = credentials.resolve(call);
        } catch (ObjectNotFoundException
                | ConnectionNotSelectedException
                | CredentialBrokerRejectedException
                | ReauthorizationRequiredException invalid) {
            throw new InvalidCredentialException();
        } catch (IllegalArgumentException malformed) {
            throw new InvalidCredentialException();
        } catch (IOException error) {
            throw new CredentialUnavailableException();
        }
        if (auth == null) throw new InvalidCredentialException();
        SecretString token;
        try {
            token = auth.bearer(jwtAccount, clock.instant());
        } catch (IllegalArgumentException invalid) {
            throw new InvalidCredentialException();
        }
        ProviderHttpRequest.Builder request =
                ProviderHttpRequest.newBuilder(method, origin + path)
                        .header("Accept", "application/json")
                        .header("Authorization", "Bearer " + token.reveal())
                        .header("X-Snowflake-Authorization-Token-Type", auth.tokenType())
                        .header("User-Agent", "dex-snowflake-connector/1.0");
        if (body != null) request.header("Content-Type", "application/json").body(body);
        return transport.send(request.build());
    }

    static final class InvalidCredentialException extends IOException {}

    static final class CredentialUnavailableException extends IOException {}
}
