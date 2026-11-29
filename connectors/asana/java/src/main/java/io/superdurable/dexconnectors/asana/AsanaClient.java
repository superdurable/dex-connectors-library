// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Asana read-only queries. */
public final class AsanaClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String DEFAULT_BASE_URL = "https://app.asana.com/api/1.0";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final long byteLimit;

    /** Bind the default provider endpoint and resolve credentials for each read. */
    public AsanaClient(CredentialProvider<SecretString> credentials) {
        this(DEFAULT_BASE_URL, credentials);
    }

    private AsanaClient(String baseUrl, CredentialProvider<SecretString> credentials) {
        this(
                credentials,
                baseUrl,
                new ProviderHttpClient(Duration.ofSeconds(20), policy(baseUrl)),
                4194304);
    }

    private static AddressPolicy policy(String baseUrl) {
        return ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl)
                        .startsWith("http://")
                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                : AddressPolicy.PUBLIC_HTTPS;
    }

    AsanaClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Asana endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static AsanaClient fromProject(LoadedProject project, String connectionName) {
        return fromProject(project, connectionName, DEFAULT_BASE_URL);
    }

    static AsanaClient fromProject(LoadedProject project, String connectionName, String baseUrl) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "asana".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Asana connection is missing"));
        if (!"asana".equals(selected.getProvider()))
            throw new IllegalArgumentException("Asana connection provider differs");

        long limit = 4194304;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "endpoint":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Asana API endpoint");
                    if (!value.textValue().isEmpty())
                        baseUrl = ProviderHttp.validateBaseUrl(value.textValue());
                    break;
                case "pollInterval":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || (value.longValue() != 0 && value.longValue() < 5000000000L))
                        throw new IllegalArgumentException("Invalid Asana poll interval");
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Asana response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Asana configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("asana", connectionName),
                        material -> {
                            if (material.size() != 1 || !material.path("access_token").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new SecretString(material.get("access_token").textValue());
                        },
                        null);
        return new AsanaClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofSeconds(20),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Read a task with its notes, workspace and custom fields. */
    public Query<GetTaskInput, Task> getTask() {
        return AsanaQueries.getTask(this);
    }

    /** Read one page of tasks in a project or section. */
    public Query<ListTasksInput, ListTasksOutput> listTasks() {
        return AsanaQueries.listTasks(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Asana operation definition", error);
        }
    }

    SecretString resolveToken(Call call) throws IOException, InterruptedException {
        return credentials.resolve(call);
    }

    ProviderHttpResponse get(String path, SecretString token)
            throws IOException, InterruptedException {
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", baseUrl + path)
                        .header("Accept", "application/json")
                        .header("Authorization", "Bearer " + token.reveal())
                        .build());
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                AsanaClient.class.getResourceAsStream("/META-INF/dex-connectors/asana/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Asana resource", e);
        }
    }
}
