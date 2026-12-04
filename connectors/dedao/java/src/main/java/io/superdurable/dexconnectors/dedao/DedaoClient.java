// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dedao;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Dedao read-only queries. */
public final class DedaoClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String DEFAULT_BASE_URL = "https://openapi.biji.com";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<Credentials> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final int byteLimit;

    /** Bind the default provider endpoint and resolve credentials for each read. */
    public DedaoClient(CredentialProvider<Credentials> credentials) {
        this(DEFAULT_BASE_URL, credentials);
    }

    private DedaoClient(String baseUrl, CredentialProvider<Credentials> credentials) {
        this(
                credentials,
                baseUrl,
                new ProviderHttpClient(Duration.ofSeconds(15), policy(baseUrl)),
                1048576);
    }

    private static AddressPolicy policy(String baseUrl) {
        return ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl)
                        .startsWith("http://")
                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                : AddressPolicy.PUBLIC_HTTPS;
    }

    DedaoClient(
            CredentialProvider<Credentials> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl);
        if (maxResponseBytes <= 0 || maxResponseBytes > (16 << 20))
            throw new IllegalArgumentException("Invalid Dedao endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static DedaoClient fromProject(LoadedProject project, String connectionName) {
        return fromProject(project, connectionName, DEFAULT_BASE_URL);
    }

    static DedaoClient fromProject(LoadedProject project, String connectionName, String baseUrl) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "dedao".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Dedao connection is missing"));
        if (!"dedao".equals(selected.getProvider()))
            throw new IllegalArgumentException("Dedao connection provider differs");
        long timeout = 15000000000L;
        int limit = 1048576;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Dedao timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Dedao response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Dedao configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("dedao", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("clientID").isTextual()
                                    || !material.path("apiKey").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new Credentials(
                                    new SecretString(material.get("apiKey").textValue()),
                                    new SecretString(material.get("clientID").textValue()));
                        },
                        null);
        return new DedaoClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Read the status of an existing note-save task. */
    public Query<GetNoteTaskStatusInput, GetNoteTaskStatusOutput> getNoteTaskStatus() {
        return new NoteTaskStatusQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Dedao operation definition", error);
        }
    }

    ProviderHttpResponse send(Call call, String taskID) throws IOException, InterruptedException {
        Credentials account;
        try {
            account = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (account == null
                || !account.apiKey.reveal().matches("[!-~]{1,1024}")
                || !account.clientID.reveal().matches("[!-~]{1,1024}"))
            throw new CredentialFailure();
        return transport.send(
                ProviderHttpRequest.newBuilder(
                                "POST", baseUrl + "/open/api/v1/resource/note/task/progress")
                        .header("Accept", "application/json")
                        .header("Authorization", account.apiKey.reveal())
                        .header("X-Client-Id", account.clientID.reveal())
                        .header("Content-Type", "application/json")
                        .body(JSON.writeValueAsBytes(Collections.singletonMap("task_id", taskID)))
                        .build());
    }

    static final class CredentialFailure extends IOException {}

    int byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                DedaoClient.class.getResourceAsStream("/META-INF/dex-connectors/dedao/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Dedao resource", e);
        }
    }
}
