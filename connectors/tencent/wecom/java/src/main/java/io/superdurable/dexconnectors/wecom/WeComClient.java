// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wecom;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for WeCom messaging operations. */
public final class WeComClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<WeComCredentials> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final long byteLimit;

    /**
     * Bind a configured API root, a caller-owned transport, and a positive response limit in bytes.
     */
    public WeComClient(
            CredentialProvider<WeComCredentials> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl).replaceAll("/+$", "");
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid WeCom endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static WeComClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "wecom".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("WeCom connection is missing"));
        if (!"wecom".equals(selected.getProvider()))
            throw new IllegalArgumentException("WeCom connection provider differs");
        long timeout = 10000000000L;
        String baseUrl = "https://qyapi.weixin.qq.com";
        long limit = 262144;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid WeCom base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid WeCom timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid WeCom response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown WeCom configuration field");
            }
        }
        ConnectionKey key = new ConnectionKey("wecom", connectionName);
        CredentialProvider<WeComCredentials> provider =
                call -> {
                    if (!connectionName.equals(call.getConnection().getName())
                            || !"wecom".equals(call.getOperation().getConnectorId()))
                        throw new IllegalArgumentException(
                                "WeCom call differs from project connection");
                    return WeComCredentials.decode(
                            project.resolveCredential(key, call.getId().value()));
                };
        return new WeComClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout), AddressPolicy.PRIVATE_NETWORK_HTTP),
                limit);
    }

    /** Bind a group robot message Mutation to this connection. */
    public Mutation<SendGroupRobotMessageInput, SentGroupRobotMessage> sendGroupRobotMessage() {
        return new SendGroupRobotMessageOperation(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid WeCom operation definition", error);
        }
    }

    WeComCredentials resolve(Call call) throws IOException, InterruptedException {
        return credentials.resolve(call);
    }

    ProviderHttpResponse send(ProviderHttpRequest request)
            throws IOException, InterruptedException {
        return transport.send(request);
    }

    ProviderHttpRequest robotRequest(String key, byte[] body) {
        return ProviderHttpRequest.newBuilder("POST", baseUrl + "/cgi-bin/webhook/send?key=" + key)
                .header("Accept", "application/json")
                .header("Content-Type", "application/json")
                .body(body)
                .build();
    }

    static Duration retryDelay(ProviderHttpResponse response) {
        return ProviderHttp.parseRetryAfter(
                response.getHeaders().first("Retry-After"), Instant.now());
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                WeComClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/tencent/wecom/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid WeCom resource", e);
        }
    }
}
