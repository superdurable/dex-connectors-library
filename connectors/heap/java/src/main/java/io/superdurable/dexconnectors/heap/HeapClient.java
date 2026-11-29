// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.heap;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Send Heap user, account, and event writes through a named environment. */
public final class HeapClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String BASE_URL = "https://heapanalytics.com";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final String appId;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final int byteLimit;

    /** Use the public API, a fifteen-second request timeout, and a 1 MiB response limit. */
    public HeapClient(String appId) {
        this(
                appId,
                BASE_URL,
                new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
                1 << 20);
    }

    /**
     * Bind a configured API root, a caller-owned transport, and a positive response limit in bytes.
     */
    public HeapClient(
            String appId, String baseUrl, ProviderHttpTransport transport, int maxResponseBytes) {
        if (appId == null || !appId.matches("[0-9]{1,32}"))
            throw new IllegalArgumentException("Heap appId must contain 1 to 32 digits");
        this.appId = appId;
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Heap endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the app ID, endpoint, timeout, and response limit from the named connection. */
    public static HeapClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "heap".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Heap connection is missing"));
        if (!"heap".equals(selected.getProvider()))
            throw new IllegalArgumentException("Heap connection provider differs");
        long timeout = 15000000000L;
        String baseUrl = "https://heapanalytics.com";
        int limit = 1048576;
        String appId = null;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "appId":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Heap appId");
                    appId = value.textValue();
                    break;
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Heap base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() <= 0)
                        throw new IllegalArgumentException("Invalid Heap timeout setting");
                    timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Heap response limit");
                    limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Heap configuration field");
            }
        }
        return new HeapClient(
                appId,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Overwrite selected properties for one Heap user. */
    public Mutation<SetUserPropertiesInput, UserPropertiesResult> setUserProperties() {
        return new HeapMutation.SetUserProperties(this);
    }

    /** Overwrite selected properties for one Heap account. */
    public Mutation<SetAccountPropertiesInput, AccountPropertiesResult> setAccountProperties() {
        return new HeapMutation.SetAccountProperties(this);
    }

    /** Record a deduplicated event for one Heap user. */
    public Mutation<TrackEventInput, EventTracked> trackEvent() {
        return new HeapMutation.TrackEvent(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Heap operation definition", error);
        }
    }

    String appId() {
        return appId;
    }

    ProviderHttpResponse post(String path, byte[] body) throws IOException, InterruptedException {
        return transport.send(
                ProviderHttpRequest.newBuilder("POST", baseUrl + path)
                        .header("Accept", "application/json")
                        .header("Content-Type", "application/json")
                        .body(body)
                        .build());
    }

    static Duration retryDelay(ProviderHttpResponse response) {
        return ProviderHttp.parseRetryAfter(
                response.getHeaders().first("Retry-After"), Instant.now());
    }

    int byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                HeapClient.class.getResourceAsStream("/META-INF/dex-connectors/heap/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Heap resource", e);
        }
    }
}
