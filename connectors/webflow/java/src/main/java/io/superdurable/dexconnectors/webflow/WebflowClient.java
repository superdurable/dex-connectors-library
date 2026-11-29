// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webflow;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Webflow read-only queries. */
public final class WebflowClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String DEFAULT_BASE_URL = "https://api.webflow.com/v2";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final long byteLimit;

    /** Bind the default provider endpoint and resolve credentials for each read. */
    public WebflowClient(CredentialProvider<SecretString> credentials) {
        this(DEFAULT_BASE_URL, credentials);
    }

    private WebflowClient(String baseUrl, CredentialProvider<SecretString> credentials) {
        this(
                credentials,
                baseUrl,
                new ProviderHttpClient(Duration.ofSeconds(15), policy(baseUrl)),
                2097152);
    }

    private static AddressPolicy policy(String baseUrl) {
        return ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl)
                        .startsWith("http://")
                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                : AddressPolicy.PUBLIC_HTTPS;
    }

    /**
     * Bind a base URL and transport with a positive limit in bytes for each successful response.
     */
    public WebflowClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Webflow endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static WebflowClient fromProject(LoadedProject project, String connectionName) {
        String baseUrl = DEFAULT_BASE_URL;
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "webflow".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Webflow connection is missing"));
        if (!"webflow".equals(selected.getProvider()))
            throw new IllegalArgumentException("Webflow connection provider differs");
        long timeout = 15000000000L;
        long limit = 2097152;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Webflow base URL");
                    if (!value.textValue().isEmpty())
                        baseUrl = ProviderHttp.validateBaseUrl(value.textValue());
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Webflow timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Webflow response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Webflow configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("webflow", connectionName),
                        material -> {
                            if (material.size() != 1 || !material.path("site_token").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new SecretString(material.get("site_token").textValue());
                        },
                        null);
        return new WebflowClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** List CMS collections in a site. */
    public Query<ListCollectionsInput, ListCollectionsOutput> listCollections() {
        return new CmsQuery<>(
                this,
                "listCollections",
                "listed",
                true,
                "collections",
                "site ID must be 24 hexadecimal characters",
                "provider returned an incomplete collection list",
                input ->
                        CmsQuery.validId(input.siteId)
                                ? "/sites/" + input.siteId + "/collections"
                                : null,
                ListCollectionsOutput::new);
    }

    /** Read a CMS collection and its schema. */
    public Query<GetCollectionInput, GetCollectionOutput> getCollection() {
        return new CmsQuery<>(
                this,
                "getCollection",
                "found",
                true,
                "id",
                "collection ID must be 24 hexadecimal characters",
                "provider returned an incomplete collection",
                input ->
                        CmsQuery.validId(input.collectionId)
                                ? "/collections/" + input.collectionId
                                : null,
                GetCollectionOutput::new);
    }

    /** List a page of staged CMS items. */
    public Query<ListCollectionItemsInput, ListCollectionItemsOutput> listCollectionItems() {
        return new CmsQuery<>(
                this,
                "listCollectionItems",
                "listed",
                false,
                "items",
                "invalid collection ID, limit, or offset",
                "provider returned an incomplete response",
                input -> CmsQuery.pagePath(input, ""),
                ListCollectionItemsOutput::new);
    }

    /** Read a staged CMS item. */
    public Query<GetCollectionItemInput, GetCollectionItemOutput> getCollectionItem() {
        return new CmsQuery<>(
                this,
                "getCollectionItem",
                "found",
                true,
                "id",
                "collection and item IDs must be 24 hexadecimal characters",
                "provider returned an incomplete response",
                input -> CmsQuery.itemPath(input, ""),
                GetCollectionItemOutput::new);
    }

    /** List a page of published CMS items. */
    public Query<ListCollectionItemsInput, ListCollectionItemsOutput> listLiveCollectionItems() {
        return new CmsQuery<>(
                this,
                "listLiveCollectionItems",
                "listed",
                false,
                "items",
                "invalid collection ID, limit, or offset",
                "provider returned an incomplete item list",
                input -> CmsQuery.pagePath(input, "/live"),
                ListCollectionItemsOutput::new);
    }

    /** Read a published CMS item. */
    public Query<GetCollectionItemInput, GetCollectionItemOutput> getLiveCollectionItem() {
        return new CmsQuery<>(
                this,
                "getLiveCollectionItem",
                "found",
                true,
                "id",
                "collection and item IDs must be 24 hexadecimal characters",
                "provider returned an incomplete item",
                input -> CmsQuery.itemPath(input, "/live"),
                GetCollectionItemOutput::new);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Webflow operation definition", error);
        }
    }

    String resolveToken(Call call) throws IOException, InterruptedException {
        SecretString account;
        try {
            account = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure("connection credentials are unavailable");
        }
        if (account == null || !account.reveal().matches("[!-~]+"))
            throw new CredentialFailure("connection credential is invalid");
        return account.reveal();
    }

    ProviderHttpResponse send(String siteToken, String path)
            throws IOException, InterruptedException {
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", baseUrl + path)
                        .header("Accept", "application/json")
                        .header("User-Agent", "superdurable-webflow/0.1")
                        .header("Authorization", "Bearer " + siteToken)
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
                WebflowClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/webflow/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Webflow resource", e);
        }
    }
}
