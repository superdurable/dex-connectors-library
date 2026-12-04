// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.instagrambusiness;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for InstagramBusiness read-only queries. */
public final class InstagramBusinessClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String DEFAULT_BASE_URL = "https://graph.facebook.com/v25.0";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final int byteLimit;

    /** Bind the default provider endpoint and resolve credentials for each read. */
    public InstagramBusinessClient(CredentialProvider<SecretString> credentials) {
        this(DEFAULT_BASE_URL, credentials);
    }

    private InstagramBusinessClient(String baseUrl, CredentialProvider<SecretString> credentials) {
        this(
                credentials,
                baseUrl,
                new ProviderHttpClient(Duration.ofSeconds(15), policy(baseUrl)),
                1048576);
    }

    private static AddressPolicy policy(String baseUrl) {
        return ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl)
                        .startsWith("http://")
                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                : AddressPolicy.PUBLIC_HTTPS;
    }

    InstagramBusinessClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException(
                    "Invalid InstagramBusiness endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static InstagramBusinessClient fromProject(
            LoadedProject project, String connectionName) {
        return fromProject(project, connectionName, DEFAULT_BASE_URL);
    }

    static InstagramBusinessClient fromProject(
            LoadedProject project, String connectionName, String baseUrl) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "instagram-business".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException(
                                        "InstagramBusiness connection is missing"));
        if (!"instagram-business".equals(selected.getProvider()))
            throw new IllegalArgumentException("InstagramBusiness connection provider differs");
        long timeout = 15000000000L;
        int limit = 1048576;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Graph API base URL");
                    if (!value.textValue().isEmpty())
                        baseUrl = ProviderHttp.validateBaseUrl(value.textValue());
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException(
                                "Invalid InstagramBusiness timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException(
                                "Invalid InstagramBusiness response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException(
                            "Unknown InstagramBusiness configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("instagram-business", connectionName),
                        material -> {
                            if (material.size() != 1
                                    || !material.path("user_access_token").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new SecretString(material.get("user_access_token").textValue());
                        },
                        null);
        return new InstagramBusinessClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Read the public identity and media count of a professional account. */
    public Query<GetAccountInput, InstagramAccount> getAccount() {
        return InstagramQueries.getAccount(this);
    }

    /** Read public metadata for one media object. */
    public Query<GetMediaInput, InstagramMedia> getMedia() {
        return InstagramQueries.getMedia(this);
    }

    /** List one page of media for a professional account. */
    public Query<ListMediaInput, MediaListPage> listMedia() {
        return InstagramQueries.listMedia(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException(
                    "Invalid InstagramBusiness operation definition", error);
        }
    }

    SecretString resolveToken(Call call) throws IOException, InterruptedException {
        return credentials.resolve(call);
    }

    ProviderHttpResponse get(String path, SecretString token)
            throws IOException, InterruptedException {
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", baseUrl + path)
                        .header("Accept", "application/json")
                        .header("Authorization", "Bearer " + token.reveal())
                        .header("User-Agent", "Dex Connector (https://superdurable.io)")
                        .build());
    }

    int byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                InstagramBusinessClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/meta/instagram-business/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid InstagramBusiness resource", e);
        }
    }
}
