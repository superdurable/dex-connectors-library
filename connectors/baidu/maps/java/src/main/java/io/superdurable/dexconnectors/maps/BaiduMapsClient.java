// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.maps;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for BaiduMaps read-only queries. */
public final class BaiduMapsClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String DEFAULT_BASE_URL = "https://api.map.baidu.com";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final int byteLimit;

    /** Bind the default provider endpoint and resolve credentials for each read. */
    public BaiduMapsClient(CredentialProvider<SecretString> credentials) {
        this(DEFAULT_BASE_URL, credentials);
    }

    /** Bind an HTTP origin with a 10-second timeout and 262144-byte response limit. */
    public BaiduMapsClient(String baseUrl, CredentialProvider<SecretString> credentials) {
        this(
                credentials,
                baseUrl,
                new ProviderHttpClient(Duration.ofSeconds(10), policy(baseUrl)),
                262144);
    }

    private static AddressPolicy policy(String baseUrl) {
        return ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl)
                        .startsWith("http://")
                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                : AddressPolicy.PUBLIC_HTTPS;
    }

    /**
     * Bind a configured API root, a caller-owned transport, and a positive response limit in bytes.
     */
    public BaiduMapsClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid BaiduMaps endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static BaiduMapsClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "baidu-maps".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("BaiduMaps connection is missing"));
        if (!"baidu-maps".equals(selected.getProvider()))
            throw new IllegalArgumentException("BaiduMaps connection provider differs");
        long timeout = 10000000000L;
        String baseUrl = DEFAULT_BASE_URL;
        int limit = 262144;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid BaiduMaps base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid BaiduMaps timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid BaiduMaps response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown BaiduMaps configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("baidu-maps", connectionName),
                        material -> {
                            if (material.size() != 1 || !material.path("access_key").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new SecretString(material.get("access_key").textValue());
                        },
                        null);
        return new BaiduMapsClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Resolve a Chinese street address using Baidu Maps. */
    public Query<GeocodeAddressInput, GeocodeAddressOutput> geocodeAddress() {
        return new GeocodingQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid BaiduMaps operation definition", error);
        }
    }

    ProviderHttpResponse send(Call call, GeocodeAddressInput input)
            throws IOException, InterruptedException {
        SecretString credential;
        try {
            credential = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (credential == null || !credential.reveal().matches("[!-~]{1,256}"))
            throw new CredentialFailure();
        String query =
                "address="
                        + encode(input.address)
                        + "&ak="
                        + encode(credential.reveal())
                        + (input.city.isEmpty() ? "" : "&city=" + encode(input.city))
                        + "&output=json";
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", baseUrl + "/geocoding/v3/?" + query)
                        .header("Accept", "application/json")
                        .build());
    }

    private static String encode(String value) throws java.io.UnsupportedEncodingException {
        return java.net.URLEncoder.encode(value, "UTF-8").replace("*", "%2A").replace("%7E", "~");
    }

    static final class CredentialFailure extends IOException {}

    int byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                BaiduMapsClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/baidu/maps/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid BaiduMaps resource", e);
        }
    }
}
