// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Contentful read-only queries. */
public final class ContentfulClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String DEFAULT_BASE_URL = "https://cdn.contentful.com";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final long byteLimit;

    /** Bind the default provider endpoint and resolve credentials for each read. */
    public ContentfulClient(CredentialProvider<SecretString> credentials) {
        this(DEFAULT_BASE_URL, credentials);
    }

    private ContentfulClient(String baseUrl, CredentialProvider<SecretString> credentials) {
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
    public ContentfulClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Contentful endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ContentfulClient fromProject(LoadedProject project, String connectionName) {
        String baseUrl = DEFAULT_BASE_URL;
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "contentful".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Contentful connection is missing"));
        if (!"contentful".equals(selected.getProvider()))
            throw new IllegalArgumentException("Contentful connection provider differs");
        long timeout = 15000000000L;
        long limit = 2097152;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Contentful base URL");
                    if (!value.textValue().isEmpty())
                        baseUrl = ProviderHttp.validateBaseUrl(value.textValue());
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Contentful timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Contentful response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Contentful configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("contentful", connectionName),
                        material -> {
                            if (material.size() != 1
                                    || !material.path("delivery_token").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new SecretString(material.get("delivery_token").textValue());
                        },
                        null);
        return new ContentfulClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Read a published entry. */
    public Query<GetEntryInput, GetEntryOutput> getEntry() {
        return new ContentfulQuery.GetEntry(this);
    }

    /** List one page of published entries. */
    public Query<ListEntriesInput, ListEntriesOutput> listEntries() {
        return new ContentfulQuery.ListEntries(this);
    }

    /** Read a published asset. */
    public Query<GetAssetInput, ContentfulReadOutput> getAsset() {
        return new ContentfulQuery.GetAsset(this);
    }

    /** List one page of published assets. */
    public Query<ContentfulPageInput, ContentfulReadOutput> listAssets() {
        return new ContentfulQuery.ListAssets(this);
    }

    /** Read a published content type. */
    public Query<GetContentTypeInput, ContentfulReadOutput> getContentType() {
        return new ContentfulQuery.GetContentType(this);
    }

    /** List one page of content types. */
    public Query<ContentfulPageInput, ContentfulReadOutput> listContentTypes() {
        return new ContentfulQuery.ListContentTypes(this);
    }

    /** Read the space metadata. */
    public Query<GetSpaceInput, ContentfulReadOutput> getSpace() {
        return new ContentfulQuery.GetSpace(this);
    }

    /** List one page of environment locales. */
    public Query<ContentfulPageInput, ContentfulReadOutput> listLocales() {
        return new ContentfulQuery.ListLocales(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Contentful operation definition", error);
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
                        .header("User-Agent", "superdurable-contentful/0.1")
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
                ContentfulClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/contentful/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Contentful resource", e);
        }
    }
}
