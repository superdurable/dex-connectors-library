// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.metaadsinsights;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Meta Ads Insights read-only queries. */
public final class MetaAdsInsightsClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String DEFAULT_BASE_URL = "https://graph.facebook.com/v25.0";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final long byteLimit;

    /**
     * Bind the public Meta Ads Insights API with a 15-second timeout and a 1 MiB response limit.
     *
     * @param credentials provider that resolves the token for each query attempt
     */
    public MetaAdsInsightsClient(CredentialProvider<SecretString> credentials) {
        this(DEFAULT_BASE_URL, credentials);
    }

    private MetaAdsInsightsClient(String baseUrl, CredentialProvider<SecretString> credentials) {
        this(
                credentials,
                baseUrl,
                new ProviderHttpClient(Duration.ofSeconds(15), policy(baseUrl)),
                1_048_576);
    }

    private static AddressPolicy policy(String baseUrl) {
        return ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl)
                        .startsWith("http://")
                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                : AddressPolicy.PUBLIC_HTTPS;
    }

    /**
     * Bind a base URL and transport with a positive limit in bytes for each successful response.
     *
     * @param credentials provider that resolves the token for each query attempt
     * @param baseUrl the API root, or an empty string for the public Meta Graph API v25.0 endpoint
     * @param transport transport for provider requests
     * @param maxResponseBytes maximum size in bytes of each successful response body
     * @throws IllegalArgumentException if the URL or byte limit is invalid
     */
    public MetaAdsInsightsClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Meta Ads Insights endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /**
     * Load the connection settings and bind its project credential provider.
     *
     * @param project the project containing the connection
     * @param connectionName name of the Meta Ads Insights connection
     * @return a client for the named connection
     * @throws IllegalArgumentException if the connection or its settings are invalid
     */
    public static MetaAdsInsightsClient fromProject(LoadedProject project, String connectionName) {
        String baseUrl = DEFAULT_BASE_URL;
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "meta-ads-insights".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Meta Ads Insights connection is missing"));
        if (!"meta-ads-insights".equals(selected.getProvider()))
            throw new IllegalArgumentException("Meta Ads Insights connection provider differs");
        long timeout = 15000000000L;
        long limit = 1_048_576;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Meta Ads Insights base URL");
                    if (!value.textValue().isEmpty())
                        baseUrl = ProviderHttp.validateBaseUrl(value.textValue());
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Meta Ads Insights timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Meta Ads Insights response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Meta Ads Insights configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("meta-ads-insights", connectionName),
                        material -> {
                            if (material.size() != 1
                                    || !material.path("user_access_token").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new SecretString(material.get("user_access_token").textValue());
                        },
                        null);
        return new MetaAdsInsightsClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /**
     * Read one ad identity and delivery status.
     *
     * @return the bound query
     */
    public Query<GetAdInput, AdMetadata> getAd() {
        return GraphQueries.getAd(this);
    }

    /**
     * List one page of ads in an account.
     *
     * @return the bound query
     */
    public Query<ListMarketingObjectsInput, MarketingObjectsPage> listAds() {
        return GraphQueries.listCollection(this, "listAds", "ads");
    }

    /**
     * List one page of ad sets in an account.
     *
     * @return the bound query
     */
    public Query<ListMarketingObjectsInput, MarketingObjectsPage> listAdSets() {
        return GraphQueries.listCollection(this, "listAdSets", "adsets");
    }

    /**
     * List one page of campaigns in an account.
     *
     * @return the bound query
     */
    public Query<ListMarketingObjectsInput, MarketingObjectsPage> listCampaigns() {
        return GraphQueries.listCollection(this, "listCampaigns", "campaigns");
    }

    /**
     * Read one page of performance metrics for an ad object.
     *
     * @return the bound query
     */
    public Query<GetInsightsInput, InsightsPage> getInsights() {
        return GraphQueries.getInsights(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Meta Ads Insights operation definition", error);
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

    ProviderHttpResponse send(String token, String path) throws IOException, InterruptedException {
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", baseUrl + path)
                        .header("Accept", "application/json")
                        .header("User-Agent", "Dex Connector (https://superdurable.io)")
                        .header("Authorization", "Bearer " + token)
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
                MetaAdsInsightsClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/meta/ads-insights/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Meta Ads Insights resource", e);
        }
    }
}
