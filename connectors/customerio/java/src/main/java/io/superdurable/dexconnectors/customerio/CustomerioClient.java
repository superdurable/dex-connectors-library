// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.customerio;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Customerio customer and campaign queries. */
public final class CustomerioClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String BASE_URL = "https://api.customer.io";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final int byteLimit;

    /** Use the public API, a fifteen-second request timeout, and a 1 MiB response limit. */
    public CustomerioClient(CredentialProvider<SecretString> credentials) {
        this(
                credentials,
                BASE_URL,
                new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
                1 << 20);
    }

    /**
     * Bind a configured API root, a caller-owned transport, and a positive response limit in bytes.
     */
    public CustomerioClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl).replaceAll("/+$", "");
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Customerio endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static CustomerioClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "customerio".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "Customerio connection is missing"));
        if (!"customerio".equals(selected.getProvider()))
            throw new IllegalArgumentException("Customerio connection provider differs");
        long timeout = 15000000000L;
        String baseUrl = BASE_URL;
        int limit = 1048576;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Customerio base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Customerio timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Customerio response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Customerio configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("customerio", connectionName),
                        material -> {
                            JsonNode token = material.get("privateKey");
                            if (material.size() != 1
                                    || token == null
                                    || !token.isTextual()
                                    || token.textValue().isEmpty())
                                throw new IllegalArgumentException(
                                        "Invalid Customerio credentials");
                            return new SecretString(token.textValue());
                        },
                        null);
        return new CustomerioClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Look up workspace customer IDs by email. */
    public Query<GetCustomersByEmailInput, CustomerLookupPage> getCustomersByEmail() {
        return new AppQueries.GetCustomersByEmail(this);
    }

    /** Read the selected campaign. */
    public Query<GetCampaignInput, CampaignSummary> getCampaign() {
        return new AppQueries.GetCampaign(this);
    }

    /** List workspace campaigns. */
    public Query<ListCampaignsInput, CampaignsPage> listCampaigns() {
        return new AppQueries.ListCampaigns(this);
    }

    /** Read campaign metrics for a UTC window. */
    public Query<GetCampaignMetricsInput, CampaignMetrics> getCampaignMetrics() {
        return new AppQueries.GetCampaignMetrics(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Customerio operation definition", error);
        }
    }

    ProviderHttpResponse send(Call call, String path) throws IOException, InterruptedException {
        SecretString key;
        try {
            key = credentials.resolve(call);
        } catch (IOException | RuntimeException error) {
            throw new CredentialFailure();
        }
        if (key == null || !ProviderHttp.isHeaderSafeCredential(key.reveal()))
            throw new CredentialFailure();
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", baseUrl + path)
                        .header("Accept", "application/json")
                        .header("Authorization", "Bearer " + key.reveal())
                        .build());
    }

    static final class CredentialFailure extends IOException {}

    static Duration retryDelay(ProviderHttpResponse response) {
        return ProviderHttp.parseRetryAfter(
                response.getHeaders().first("Retry-After"), Instant.now());
    }

    int byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                CustomerioClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/customerio/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Customerio resource", e);
        }
    }
}
