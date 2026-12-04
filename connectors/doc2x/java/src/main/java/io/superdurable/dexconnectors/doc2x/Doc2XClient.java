// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.doc2x;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Doc2X read-only queries. */
public final class Doc2XClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String DEFAULT_BASE_URL = "https://v2.doc2x.noedgeai.com";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final int byteLimit;

    /** Bind the default provider endpoint and resolve credentials for each read. */
    public Doc2XClient(CredentialProvider<SecretString> credentials) {
        this(DEFAULT_BASE_URL, credentials);
    }

    private Doc2XClient(String baseUrl, CredentialProvider<SecretString> credentials) {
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

    Doc2XClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl);
        if (maxResponseBytes <= 0 || maxResponseBytes > (16 << 20))
            throw new IllegalArgumentException("Invalid Doc2X endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static Doc2XClient fromProject(LoadedProject project, String connectionName) {
        return fromProject(project, connectionName, DEFAULT_BASE_URL);
    }

    static Doc2XClient fromProject(LoadedProject project, String connectionName, String baseUrl) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "doc2x".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Doc2X connection is missing"));
        if (!"doc2x".equals(selected.getProvider()))
            throw new IllegalArgumentException("Doc2X connection provider differs");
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
                        throw new IllegalArgumentException("Invalid Doc2X timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Doc2X response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Doc2X configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("doc2x", connectionName),
                        material -> {
                            if (material.size() != 1 || !material.path("apiKey").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new SecretString(material.get("apiKey").textValue());
                        },
                        null);
        return new Doc2XClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Read the status of an existing PDF parsing task. */
    public Query<GetParseStatusInput, GetParseStatusOutput> getParseStatus() {
        return new ParseStatusQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Doc2X operation definition", error);
        }
    }

    ProviderHttpResponse send(Call call, String path) throws IOException, InterruptedException {
        SecretString account;
        try {
            account = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (account == null || !account.reveal().matches("[!-~]{1,1024}"))
            throw new CredentialFailure();
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", baseUrl + path)
                        .header("Accept", "application/json")
                        .header("Authorization", "Bearer " + account.reveal())
                        .build());
    }

    static final class CredentialFailure extends IOException {}

    int byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                Doc2XClient.class.getResourceAsStream("/META-INF/dex-connectors/doc2x/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Doc2X resource", e);
        }
    }
}
