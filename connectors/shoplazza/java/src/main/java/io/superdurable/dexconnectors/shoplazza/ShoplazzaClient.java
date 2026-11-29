// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shoplazza;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Shoplazza read-only queries. */
public final class ShoplazzaClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String shopUrl;
    private final long byteLimit;

    /** Bind the store system domain and resolve its credentials for each read. */
    public ShoplazzaClient(String shopDomain, CredentialProvider<SecretString> credentials) {
        this(
                credentials,
                shopDomain,
                new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
                262144);
    }

    /**
     * Bind a store system domain and transport with a positive limit in bytes for each successful
     * response.
     */
    public ShoplazzaClient(
            CredentialProvider<SecretString> credentials,
            String shopDomain,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (shopDomain == null
                || !shopDomain.matches("[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\\.myshoplaza\\.com"))
            throw new IllegalArgumentException("Invalid Shoplazza system domain");
        this.shopUrl = "https://" + shopDomain;
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Shoplazza endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ShoplazzaClient fromProject(LoadedProject project, String connectionName) {
        return fromProject(project, connectionName, null);
    }

    static ShoplazzaClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        String shopDomain = "";
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "shoplazza".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Shoplazza connection is missing"));
        if (!"shoplazza".equals(selected.getProvider()))
            throw new IllegalArgumentException("Shoplazza connection provider differs");
        long timeout = 10000000000L;
        long limit = 262144;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "shopDomain":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Shoplazza system domain");
                    shopDomain = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Shoplazza timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Shoplazza response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Shoplazza configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("shoplazza", connectionName),
                        material -> {
                            if (material.size() != 1 || !material.path("access_token").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new SecretString(material.get("access_token").textValue());
                        },
                        null);
        return new ShoplazzaClient(
                provider,
                shopDomain,
                transport != null
                        ? transport
                        : new ProviderHttpClient(
                                Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Read the connected store’s identity and billing currency. */
    public Query<GetShopInput, GetShopOutput> getShop() {
        return new ShopQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Shoplazza operation definition", error);
        }
    }

    String resolveToken(Call call) throws IOException, InterruptedException {
        SecretString account;
        try {
            account = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure("connection credentials are unavailable");
        }
        if (account == null
                || account.reveal().length() > 2048
                || !account.reveal().matches("[!-~]+"))
            throw new CredentialFailure("connection credentials are invalid");
        return account.reveal();
    }

    ProviderHttpResponse send(String token) throws IOException, InterruptedException {
        return transport.send(
                ProviderHttpRequest.newBuilder(
                                "GET",
                                shopUrl
                                        + "/openapi/2027-01/shop?fields=id&fields=name&fields=domain&fields=currency")
                        .header("Accept", "application/json")
                        .header("Access-Token", token)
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
                ShoplazzaClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/shoplazza/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Shoplazza resource", e);
        }
    }
}
