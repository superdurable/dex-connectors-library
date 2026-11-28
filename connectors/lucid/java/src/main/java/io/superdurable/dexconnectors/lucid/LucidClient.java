// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lucid;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Lucid read-only queries. */
public final class LucidClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String DEFAULT_BASE_URL = "https://api.lucid.co/v1";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final int byteLimit;

    /** Bind the default provider endpoint and resolve credentials for each read. */
    public LucidClient(CredentialProvider<SecretString> credentials) {
        this(DEFAULT_BASE_URL, credentials);
    }

    private LucidClient(String baseUrl, CredentialProvider<SecretString> credentials) {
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

    LucidClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Lucid endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static LucidClient fromProject(LoadedProject project, String connectionName) {
        String baseUrl = DEFAULT_BASE_URL;
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "lucid".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Lucid connection is missing"));
        if (!"lucid".equals(selected.getProvider()))
            throw new IllegalArgumentException("Lucid connection provider differs");
        long timeout = 15000000000L;
        int limit = 2097152;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Lucid API base URL");
                    if (!value.textValue().isEmpty())
                        baseUrl = ProviderHttp.validateBaseUrl(value.textValue());
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Lucid timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Lucid response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Lucid configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("lucid", connectionName),
                        material -> {
                            if (material.size() != 1 || !material.path("api_key").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new SecretString(material.get("api_key").textValue());
                        },
                        null);
        return new LucidClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** List a page of accessible documents. */
    public Query<ListDocumentsInput, DocumentsPage> listDocuments() {
        return DocumentQueries.listDocuments(this);
    }

    /** Read selected metadata for one document. */
    public Query<GetDocumentInput, DocumentDetails> getDocument() {
        return DocumentQueries.getDocument(this);
    }

    /** Search accessible documents by keywords. */
    public Query<SearchDocumentsInput, DocumentsPage> searchDocuments() {
        return DocumentQueries.searchDocuments(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Lucid operation definition", error);
        }
    }

    SecretString resolveToken(Call call) throws IOException, InterruptedException {
        return credentials.resolve(call);
    }

    ProviderHttpResponse request(String path, byte[] body, SecretString token)
            throws IOException, InterruptedException {
        ProviderHttpRequest.Builder request =
                ProviderHttpRequest.newBuilder(body == null ? "GET" : "POST", baseUrl + path)
                        .header("Accept", "application/json")
                        .header("Lucid-Api-Version", "1")
                        .header("Authorization", "Bearer " + token.reveal());
        if (body != null) request.header("Content-Type", "application/json").body(body);
        return transport.send(request.build());
    }

    int byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                LucidClient.class.getResourceAsStream("/META-INF/dex-connectors/lucid/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Lucid resource", e);
        }
    }
}
