// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cohere;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Cohere read-only queries. */
public final class CohereClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final long byteLimit;

    /** Bind the Cohere API endpoint and resolve its credentials for each read. */
    public CohereClient(String baseUrl, CredentialProvider<SecretString> credentials) {
        this(
                credentials,
                baseUrl,
                new ProviderHttpClient(Duration.ofSeconds(30), policy(baseUrl)),
                4194304);
    }

    private static AddressPolicy policy(String baseUrl) {
        return ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? "https://api.cohere.com" : baseUrl)
                        .startsWith("http://")
                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                : AddressPolicy.PUBLIC_HTTPS;
    }

    /**
     * Bind a base URL and transport with a positive limit in bytes for each successful response.
     */
    public CohereClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl =
                ProviderHttp.validateBaseUrl(
                        baseUrl.isEmpty() ? "https://api.cohere.com" : baseUrl);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Cohere endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static CohereClient fromProject(LoadedProject project, String connectionName) {
        String baseUrl = "https://api.cohere.com";
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "cohere".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Cohere connection is missing"));
        if (!"cohere".equals(selected.getProvider()))
            throw new IllegalArgumentException("Cohere connection provider differs");
        long timeout = 30000000000L;
        long limit = 4194304;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Cohere base URL");
                    if (!value.textValue().isEmpty())
                        baseUrl = ProviderHttp.validateBaseUrl(value.textValue());
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Cohere timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Cohere response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Cohere configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("cohere", connectionName),
                        material -> {
                            if (material.size() != 1 || !material.path("api_key").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new SecretString(material.get("api_key").textValue());
                        },
                        null);
        return new CohereClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Generate one reply to a text conversation. */
    public Query<ChatInput, ChatOutput> chat() {
        return new CohereQuery.Chat(this);
    }

    /** Embed a batch of texts as ordered vectors. */
    public Query<EmbedInput, EmbedOutput> embed() {
        return new CohereQuery.Embed(this);
    }

    /** Rank input documents by relevance to a query. */
    public Query<RerankInput, RerankOutput> rerank() {
        return new CohereQuery.Rerank(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Cohere operation definition", error);
        }
    }

    String resolveToken(Call call) throws IOException, InterruptedException {
        SecretString account;
        try {
            account = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure("connection credentials are unavailable");
        }
        if (account == null || !ProviderHttp.isHeaderSafeCredential(account.reveal()))
            throw new CredentialFailure("connection credentials are invalid");
        return account.reveal();
    }

    ProviderHttpResponse send(String token, String path, byte[] payload)
            throws IOException, InterruptedException {
        return transport.send(
                ProviderHttpRequest.newBuilder("POST", baseUrl + path)
                        .header("Accept", "application/json")
                        .header("Content-Type", "application/json")
                        .header("Authorization", "Bearer " + token)
                        .body(payload)
                        .build());
    }

    static final class CredentialFailure extends IOException {
        CredentialFailure(String message) {
            super(message);
        }
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                CohereClient.class.getResourceAsStream("/META-INF/dex-connectors/cohere/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Cohere resource", e);
        }
    }
}
