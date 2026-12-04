// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.miro;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Miro read-only queries. */
public final class MiroClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String DEFAULT_BASE_URL = "https://api.miro.com/v2";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final long byteLimit;

    /**
     * Bind the public Miro API with a 15-second timeout and a 1 MiB response limit.
     *
     * @param credentials provider that resolves the token for each query attempt
     */
    public MiroClient(CredentialProvider<SecretString> credentials) {
        this(DEFAULT_BASE_URL, credentials);
    }

    private MiroClient(String baseUrl, CredentialProvider<SecretString> credentials) {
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
     * @param baseUrl the API root, or an empty string for the public Miro v2 endpoint
     * @param transport transport for provider requests
     * @param maxResponseBytes maximum size in bytes of each successful response body
     * @throws IllegalArgumentException if the URL or byte limit is invalid
     */
    public MiroClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Miro endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /**
     * Load the connection settings and bind its project credential provider.
     *
     * @param project the project containing the connection
     * @param connectionName name of the Miro connection
     * @return a client for the named connection
     * @throws IllegalArgumentException if the connection or its settings are invalid
     */
    public static MiroClient fromProject(LoadedProject project, String connectionName) {
        String baseUrl = DEFAULT_BASE_URL;
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "miro".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Miro connection is missing"));
        if (!"miro".equals(selected.getProvider()))
            throw new IllegalArgumentException("Miro connection provider differs");
        long timeout = 15000000000L;
        long limit = 1_048_576;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Miro base URL");
                    if (!value.textValue().isEmpty())
                        baseUrl = ProviderHttp.validateBaseUrl(value.textValue());
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Miro timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Miro response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Miro configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("miro", connectionName),
                        material -> {
                            if (material.size() != 1
                                    || !material.path("access_token").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new SecretString(material.get("access_token").textValue());
                        },
                        null);
        return new MiroClient(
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
     * Read a board identity and title.
     *
     * @return the bound query
     */
    public Query<GetBoardInput, BoardMetadata> getBoard() {
        return new MiroQuery.GetBoard(this);
    }

    /**
     * Read one page of accessible boards.
     *
     * @return the bound query
     */
    public Query<ListBoardsInput, BoardsPage> listBoards() {
        return new MiroQuery.ListBoards(this);
    }

    /**
     * Read one cursor page of board items.
     *
     * @return the bound query
     */
    public Query<ListBoardItemsInput, BoardItemsPage> listBoardItems() {
        return new MiroQuery.ListBoardItems(this);
    }

    /**
     * Read one board item.
     *
     * @return the bound query
     */
    public Query<GetBoardItemInput, BoardItemMetadata> getBoardItem() {
        return new MiroQuery.GetBoardItem(this);
    }

    /**
     * Read one offset page of board members.
     *
     * @return the bound query
     */
    public Query<ListBoardMembersInput, BoardMembersPage> listBoardMembers() {
        return new MiroQuery.ListBoardMembers(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Miro operation definition", error);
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
                MiroClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/miro/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Miro resource", e);
        }
    }
}
