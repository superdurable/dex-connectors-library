// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.plaid;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Plaid account and Item operations. */
public final class PlaidClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<Credentials> credentials;
    private final ProviderHttpTransport transport;
    private final long byteLimit;
    private final String baseUrl;

    /**
     * Plaid client identifier, environment secret and linked Item token resolved as one credential.
     */
    public static final class Credentials {
        private final SecretString clientId, secret, accessToken;

        /**
         * Bind the private fields supplied by Dex Web. Construction performs no I/O.
         *
         * @param clientId Plaid API client identifier.
         * @param secret Environment-specific Plaid API secret.
         * @param accessToken Access token bound to the linked Item.
         */
        public Credentials(SecretString clientId, SecretString secret, SecretString accessToken) {
            this.clientId = Objects.requireNonNull(clientId);
            this.secret = Objects.requireNonNull(secret);
            this.accessToken = Objects.requireNonNull(accessToken);
        }
    }

    /**
     * Bind a call-time credential source and transport. The response bound is in bytes.
     *
     * @param credentials Resolves the three credential fields at each call.
     * @param transport Bounded provider transport.
     * @param maxResponseBytes Positive maximum size of a response body in bytes.
     * @param baseUrl Plaid API root for this environment.
     */
    public PlaidClient(
            CredentialProvider<Credentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes,
            String baseUrl) {
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl).replaceAll("/+$", "");
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes;
    }

    /**
     * Load the connection's settings and bind its project credential provider.
     *
     * @param project Loaded Dex project configuration snapshot.
     * @param connectionName Named Plaid connection in the project.
     * @return Client that resolves the current stored secret for each request.
     */
    public static PlaidClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "plaid".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Plaid connection is missing"));
        if (!"plaid".equals(selected.getProvider()))
            throw new IllegalArgumentException("Plaid connection provider differs");
        long timeout = 15000000000L;
        long limit = 1048576;
        String baseUrl = "https://sandbox.plaid.com";
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Plaid base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Plaid timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Plaid response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Plaid configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("plaid", connectionName),
                        material -> {
                            if (material.size() != 3
                                    || !material.path("client_id").isTextual()
                                    || !material.path("secret").isTextual()
                                    || !material.path("access_token").isTextual())
                                throw new IllegalArgumentException(
                                        "invalid Plaid credential fields");
                            return new Credentials(
                                    new SecretString(material.get("client_id").textValue()),
                                    new SecretString(material.get("secret").textValue()),
                                    new SecretString(material.get("access_token").textValue()));
                        },
                        null);
        return new PlaidClient(
                provider,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit,
                baseUrl);
    }

    /**
     * Read linked account routing metadata.
     *
     * @return Query that selects the found branch for the requested Item’s accounts.
     */
    public Query<GetAccountsInput, AccountsSnapshot> getAccounts() {
        return new PlaidQuery<>(
                this,
                "getAccounts",
                "/accounts/get",
                input -> input != null && PlaidItemFields.validId(input.itemId),
                new AccountsSnapshot("", Collections.emptyList()),
                PlaidItemFields::accounts,
                "Plaid returned invalid accounts JSON");
    }

    /**
     * Read the Item identity and its enabled products.
     *
     * @return Query bound to this connection’s Item.
     */
    public Query<GetItemInput, ItemSummary> getItem() {
        return new PlaidQuery<>(
                this,
                "getItem",
                "/item/get",
                input -> true,
                new ItemSummary("", "", Collections.emptyList()),
                (input, fields) -> PlaidItemFields.item(fields),
                "Plaid returned invalid Item JSON");
    }

    /**
     * Disconnect the Item bound to this connection.
     *
     * @return Mutation that invalidates the token on confirmed removal.
     */
    public Mutation<RemoveItemInput, ItemRemoval> removeItem() {
        return new RemoveItemOperation(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Plaid operation definition", error);
        }
    }

    PlaidResponse postItem(Call call, String path) throws InterruptedException {
        Credentials resolved;
        try {
            resolved = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            resolved = null;
        }
        if (resolved == null
                || !ProviderHttp.isHeaderSafeCredential(resolved.clientId.reveal())
                || !ProviderHttp.isHeaderSafeCredential(resolved.secret.reveal())
                || resolved.accessToken.reveal().isEmpty())
            return PlaidResponse.failed(0, FailureKind.AUTHENTICATION, Duration.ZERO);
        byte[] body =
                JSON.createObjectNode()
                        .put("access_token", resolved.accessToken.reveal())
                        .toString()
                        .getBytes(java.nio.charset.StandardCharsets.UTF_8);
        ProviderHttpRequest request =
                ProviderHttpRequest.newBuilder("POST", baseUrl + path)
                        .header("Accept", "application/json")
                        .header("Content-Type", "application/json")
                        .header("Plaid-Client-Id", resolved.clientId.reveal())
                        .header("Plaid-Secret", resolved.secret.reveal())
                        .body(body)
                        .build();
        try (ProviderHttpResponse response = transport.send(request)) {
            int status = response.getStatusCode();
            if (status == 429 || status == 408 || status >= 500) {
                return PlaidResponse.failed(
                        status,
                        status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now()));
            }
            try {
                return new PlaidResponse(
                        status, response.readBoundedBody(byteLimit), null, Duration.ZERO);
            } catch (BodyTooLargeException tooLarge) {
                return PlaidResponse.failed(status, FailureKind.RESPONSE_TOO_LARGE, Duration.ZERO);
            } catch (IOException interrupted) {
                return PlaidResponse.failed(status, FailureKind.TRANSPORT, Duration.ZERO);
            }
        } catch (IOException failure) {
            return PlaidResponse.failed(0, FailureKind.TRANSPORT, Duration.ZERO);
        }
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                PlaidClient.class.getResourceAsStream("/META-INF/dex-connectors/plaid/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Plaid resource", e);
        }
    }
}
