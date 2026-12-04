// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.enlvon;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Enlvon read-only queries. */
public final class EnlvonClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String DEFAULT_BASE_URL = "https://enlvon.com";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final long byteLimit;

    /** Bind the default provider endpoint and resolve credentials for each read. */
    public EnlvonClient(CredentialProvider<SecretString> credentials) {
        this(
                credentials,
                new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
                2097152);
    }

    EnlvonClient(
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Enlvon endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static EnlvonClient fromProject(LoadedProject project, String connectionName) {
        return fromProject(project, connectionName, null);
    }

    static EnlvonClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "enlvon".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Enlvon connection is missing"));
        if (!"enlvon".equals(selected.getProvider()))
            throw new IllegalArgumentException("Enlvon connection provider differs");
        long timeout = 10_000_000_000L;
        long limit = 2097152;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual()
                            || !(value.asText().isEmpty()
                                    || DEFAULT_BASE_URL.equals(value.asText())
                                    || (DEFAULT_BASE_URL + "/").equals(value.asText())))
                        throw new IllegalArgumentException("Invalid Enlvon provider origin");
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Enlvon timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Enlvon response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Enlvon configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("enlvon", connectionName),
                        material -> {
                            if (material.size() != 1 || !material.path("api_key").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new SecretString(material.get("api_key").textValue());
                        },
                        null);
        return new EnlvonClient(
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS)
                        : transport,
                limit);
    }

    /** Search electricity policy cards. */
    public Query<SearchPoliciesInput, SearchPoliciesOutput> searchPolicies() {
        return new PolicyCardQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Enlvon operation definition", error);
        }
    }

    String token(Call call) throws CredentialFailure, InterruptedException {
        SecretString account;
        try {
            account = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (account == null || !account.reveal().matches("enl_[!-~]{0,2044}"))
            throw new CredentialFailure();
        return account.reveal();
    }

    ProviderHttpResponse lookup(SearchPoliciesInput input, String token)
            throws IOException, InterruptedException {
        String phrase =
                java.net.URLEncoder.encode(input.query, "UTF-8")
                        .replace("*", "%2A")
                        .replace("%7E", "~");
        String url =
                DEFAULT_BASE_URL
                        + "/api/search?q="
                        + phrase
                        + (input.topK > 0 ? "&top_k=" + input.topK : "");
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", url)
                        .header("X-Api-Key", token)
                        .header("Accept", "application/json")
                        .build());
    }

    static final class CredentialFailure extends IOException {}

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                EnlvonClient.class.getResourceAsStream("/META-INF/dex-connectors/enlvon/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Enlvon resource", e);
        }
    }
}
