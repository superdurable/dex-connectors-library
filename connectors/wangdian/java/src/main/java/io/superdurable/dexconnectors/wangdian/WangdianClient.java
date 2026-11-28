// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wangdian;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Wangdian read-only queries. */
public final class WangdianClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String DEFAULT_BASE_URL = "https://openapi.huice.com";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<Credentials> credentials;
    private final ProviderHttpTransport transport;
    private final int byteLimit;

    /** Bind the default provider endpoint and resolve credentials for each read. */
    public WangdianClient(CredentialProvider<Credentials> credentials) {
        this(
                credentials,
                new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
                2097152);
    }

    WangdianClient(
            CredentialProvider<Credentials> credentials,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0) throw new IllegalArgumentException("Invalid shop response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static WangdianClient fromProject(LoadedProject project, String connectionName) {
        return fromProject(project, connectionName, null);
    }

    static WangdianClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "wangdian".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Wangdian connection is missing"));
        if (!"wangdian".equals(selected.getProvider()))
            throw new IllegalArgumentException("Wangdian connection provider differs");
        long timeout = 10000000000L;
        int limit = 2097152;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual()
                            || !(value.textValue().isEmpty()
                                    || DEFAULT_BASE_URL.equals(
                                            ProviderHttp.validateBaseUrl(value.textValue()))))
                        throw new IllegalArgumentException(
                                "Wangdian requires its documented HTTPS origin");
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Wangdian timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Wangdian response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Wangdian configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("wangdian", connectionName),
                        material -> {
                            if (material.size() != 3
                                    || !material.path("sid").isTextual()
                                    || !material.path("app_key").isTextual()
                                    || !material.path("app_secret").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new Credentials(
                                    new SecretString(material.get("sid").textValue()),
                                    new SecretString(material.get("app_key").textValue()),
                                    new SecretString(material.get("app_secret").textValue()));
                        },
                        null);
        return new WangdianClient(
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS)
                        : transport,
                limit);
    }

    /** List one page of enabled shops. */
    public Query<ListShopsInput, ListShopsOutput> listShops() {
        return new ListShopsQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Wangdian operation definition", error);
        }
    }

    Credentials resolveCredentials(Call call) throws IOException, InterruptedException {
        return credentials.resolve(call);
    }

    ProviderHttpResponse listShops(Map<String, List<String>> fields)
            throws IOException, InterruptedException {
        return transport.send(
                ProviderHttpRequest.newBuilder("POST", DEFAULT_BASE_URL + "/openapi/shop.php")
                        .header("Accept", "application/json")
                        .header("Content-Type", "application/x-www-form-urlencoded")
                        .body(
                                ProviderHttp.encodeQueryValues(fields)
                                        .getBytes(java.nio.charset.StandardCharsets.UTF_8))
                        .build());
    }

    int byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                WangdianClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/wangdian/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Wangdian resource", e);
        }
    }
}
