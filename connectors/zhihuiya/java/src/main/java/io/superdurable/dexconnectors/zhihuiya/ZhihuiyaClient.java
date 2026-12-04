// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zhihuiya;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Zhihuiya read-only queries. */
public final class ZhihuiyaClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final long byteLimit;

    /**
     * Bind a call-time credential source and transport. Responses are limited to 1–16777216 bytes.
     */
    public ZhihuiyaClient(
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0 || maxResponseBytes > (16L << 20))
            throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ZhihuiyaClient fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /** Bind a project connection with an injected transport for network testing. */
    public static ZhihuiyaClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static ZhihuiyaClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "zhihuiya".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Zhihuiya connection is missing"));
        if (!"zhihuiya".equals(selected.getProvider()))
            throw new IllegalArgumentException("Zhihuiya connection provider differs");
        long timeout = 10000000000L;
        long limit = 262144;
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
                        throw new IllegalArgumentException("Invalid Zhihuiya timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Zhihuiya response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Zhihuiya configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("zhihuiya", connectionName),
                        material -> {
                            if (material.size() != 1 || !material.path("apiKey").isTextual())
                                throw new IllegalArgumentException("invalid credential fields");
                            return new SecretString(material.get("apiKey").textValue());
                        },
                        null);
        return new ZhihuiyaClient(
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS)
                        : transport,
                limit);
    }

    /** Bind the read-only patent valuation query. */
    public Query<GetPatentValuationInput, GetPatentValuationOutput> getPatentValuation() {
        return new GetPatentValuationQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Zhihuiya operation definition", error);
        }
    }

    SecretString resolveCredentials(Call call) throws IOException, InterruptedException {
        SecretString resolved;
        try {
            resolved = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (resolved == null
                || (!resolved.reveal().startsWith("sk-")
                        || !resolved.reveal().matches("[!-~]{1,1024}")))
            throw new CredentialFailure();
        return resolved;
    }

    ProviderHttpResponse send(SecretString credentials, String number)
            throws IOException, InterruptedException {
        String url =
                "https://connect.zhihuiya.com/patent-valuation-data/patent_valuation?patent_number="
                        + number;
        String authorization = "Bearer " + credentials.reveal();
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", url)
                        .header("Accept", "application/json")
                        .header("Authorization", authorization)
                        .build());
    }

    static final class CredentialFailure extends IOException {
        CredentialFailure() {
            super("Zhihuiya API key is unavailable or invalid");
        }
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                ZhihuiyaClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/zhihuiya/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Zhihuiya resource", e);
        }
    }
}
