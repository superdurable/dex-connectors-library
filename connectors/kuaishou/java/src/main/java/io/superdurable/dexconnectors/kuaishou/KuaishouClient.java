// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaishou;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Kuaishou read-only queries. */
public final class KuaishouClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<Credentials> credentials;
    private final ProviderHttpTransport transport;
    private final long byteLimit;
    private final String baseUrl;
    private final int pageSize;

    /** App ID and access token resolved together for each provider call. */
    public static final class Credentials {
        final String appId;
        private final SecretString accessToken;

        /** Bind the application's key and secret without contacting Kuaishou. */
        public Credentials(String appId, SecretString accessToken) {
            this.appId = Objects.requireNonNull(appId);
            this.accessToken = Objects.requireNonNull(accessToken);
        }
    }

    /** Bind a call-time credential source and transport. The response bound is in bytes. */
    public KuaishouClient(
            CredentialProvider<Credentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes,
            String baseUrl,
            int pageSize) {
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl).replaceAll("/+$", "");
        java.net.URI origin = java.net.URI.create(this.baseUrl);
        if (!origin.getRawPath().isEmpty()
                || origin.getRawQuery() != null
                || origin.getRawFragment() != null)
            throw new IllegalArgumentException("Kuaishou base URL requires an origin");
        if (pageSize < 1 || pageSize > 200)
            throw new IllegalArgumentException("Kuaishou page size must be between 1 and 200");
        this.pageSize = pageSize;
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static KuaishouClient fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /** Bind a project connection with an injected transport for network testing. */
    public static KuaishouClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static KuaishouClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "kuaishou".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "Kuaishou connection is missing"));
        if (!"kuaishou".equals(selected.getProvider()))
            throw new IllegalArgumentException("Kuaishou connection provider differs");
        long timeout = 15000000000L;
        long limit = 262144;
        int pageSize = 20;
        String baseUrl = "https://open.kuaishou.com";
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Kuaishou base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Kuaishou timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Kuaishou response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                case "pageSize":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Kuaishou page size");
                    if (value.intValue() != 0) pageSize = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Kuaishou configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("kuaishou", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("appID").isTextual()
                                    || !material.path("accessToken").isTextual())
                                throw new IllegalArgumentException("invalid credential fields");
                            return new Credentials(
                                    material.get("appID").textValue(),
                                    new SecretString(material.get("accessToken").textValue()));
                        },
                        null);
        return new KuaishouClient(
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout),
                                baseUrl.startsWith("http://")
                                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                        : AddressPolicy.PUBLIC_HTTPS)
                        : transport,
                limit,
                baseUrl,
                pageSize);
    }

    /** Bind the read-only authorized video metadata query. */
    public Query<ListUserVideosInput, UserVideosPage> listUserVideos() {
        return new ListUserVideosQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Kuaishou operation definition", error);
        }
    }

    Credentials resolveCredentials(Call call) throws IOException, InterruptedException {
        Credentials resolved;
        try {
            resolved = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (resolved == null
                || !opaque(resolved.appId, 4096)
                || !opaque(resolved.accessToken.reveal(), 4096)) throw new CredentialFailure();
        return resolved;
    }

    static boolean opaque(String value, int limit) {
        return !value.isEmpty()
                && value.length() <= limit
                && value.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    int pageSize() {
        return pageSize;
    }

    ProviderHttpResponse send(Credentials credentials, String cursor)
            throws IOException, InterruptedException {
        String path =
                "/openapi/photo/list?access_token="
                        + encode(credentials.accessToken.reveal())
                        + "&app_id="
                        + encode(credentials.appId)
                        + "&count="
                        + pageSize;
        if (!cursor.isEmpty()) path += "&cursor=" + encode(cursor);
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", baseUrl + path)
                        .header("Accept", "application/json")
                        .build());
    }

    private static String encode(String value) throws IOException {
        return java.net.URLEncoder.encode(value, "UTF-8").replace("*", "%2A").replace("%7E", "~");
    }

    static final class CredentialFailure extends IOException {
        CredentialFailure() {
            super("Kuaishou app credentials are unavailable or invalid");
        }
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                KuaishouClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/kuaishou/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Kuaishou resource", e);
        }
    }
}
