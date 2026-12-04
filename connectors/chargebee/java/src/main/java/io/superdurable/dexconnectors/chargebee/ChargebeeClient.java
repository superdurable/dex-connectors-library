// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Chargebee read-only queries. */
public final class ChargebeeClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final long byteLimit;

    /** Bind the site API endpoint and resolve its credentials for each read. */
    public ChargebeeClient(String baseUrl, CredentialProvider<SecretString> credentials) {
        this(
                credentials,
                baseUrl,
                new ProviderHttpClient(Duration.ofSeconds(15), policy(baseUrl)),
                1048576);
    }

    private static AddressPolicy policy(String baseUrl) {
        return ProviderHttp.validateBaseUrl(baseUrl).startsWith("http://")
                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                : AddressPolicy.PUBLIC_HTTPS;
    }

    /**
     * Bind a base URL and transport with a positive limit in bytes for each successful response.
     */
    public ChargebeeClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Chargebee endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ChargebeeClient fromProject(LoadedProject project, String connectionName) {
        String baseUrl = "";
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "chargebee".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Chargebee connection is missing"));
        if (!"chargebee".equals(selected.getProvider()))
            throw new IllegalArgumentException("Chargebee connection provider differs");
        long timeout = 15000000000L;
        long limit = 1048576;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Chargebee base URL");
                    if (!value.textValue().isEmpty())
                        baseUrl = ProviderHttp.validateBaseUrl(value.textValue());
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Chargebee timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Chargebee response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Chargebee configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("chargebee", connectionName),
                        material -> {
                            if (material.size() != 1 || !material.path("api_key").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new SecretString(material.get("api_key").textValue());
                        },
                        null);
        return new ChargebeeClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Read one subscription by its Chargebee ID. */
    public Query<GetSubscriptionInput, SubscriptionStatus> getSubscription() {
        return new ChargebeeQuery.GetSubscription(this);
    }

    /** List a page of subscription metadata. */
    public Query<ListSubscriptionsInput, SubscriptionPage> listSubscriptions() {
        return new ChargebeeQuery.ListSubscriptions(this);
    }

    /** Read one customer by its Chargebee ID. */
    public Query<GetCustomerInput, CustomerIdentity> getCustomer() {
        return new ChargebeeQuery.GetCustomer(this);
    }

    /** List a page of customer metadata. */
    public Query<ListCustomersInput, CustomerPage> listCustomers() {
        return new ChargebeeQuery.ListCustomers(this);
    }

    /** Read one invoice by its Chargebee ID. */
    public Query<GetInvoiceInput, InvoiceStatus> getInvoice() {
        return new ChargebeeQuery.GetInvoice(this);
    }

    /** List a page of invoice metadata. */
    public Query<ListInvoicesInput, InvoicePage> listInvoices() {
        return new ChargebeeQuery.ListInvoices(this);
    }

    /** Read one event by its Chargebee ID. */
    public Query<GetEventInput, EventSummary> getEvent() {
        return new ChargebeeQuery.GetEvent(this);
    }

    /** List a page of event metadata. */
    public Query<ListEventsInput, EventPage> listEvents() {
        return new ChargebeeQuery.ListEvents(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Chargebee operation definition", error);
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
                || account.reveal().contains(":")
                || !ProviderHttp.isHeaderSafeCredential(account.reveal()))
            throw new CredentialFailure("connection credentials are invalid");
        return account.reveal();
    }

    static String basicPayload(String key) {
        return Base64.getEncoder()
                .encodeToString((key + ":").getBytes(java.nio.charset.StandardCharsets.UTF_8));
    }

    ProviderHttpResponse send(String token, String path) throws IOException, InterruptedException {
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", baseUrl + path)
                        .header("Accept", "application/json")
                        .header("Authorization", "Basic " + basicPayload(token))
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
                ChargebeeClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/chargebee/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Chargebee resource", e);
        }
    }
}
