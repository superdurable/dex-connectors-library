// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.okki;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.net.URI;
import java.time.*;
import java.util.*;

/** Shared binding for OKKI field metadata and renewable company credentials. */
public final class OkkiClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private static final JsonNode AUTHORIZATION = readResource("refresh-authorization.json");
    private final CredentialProvider<OkkiCredentials> credentials;
    private final ManifestCredentialRefreshDriver<OkkiCredentials> refresh;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final long byteLimit;

    /**
     * Bind a configured API root, a caller-owned transport, and a positive response limit in bytes.
     */
    public OkkiClient(
            CredentialProvider<OkkiCredentials> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        String validated = ProviderHttp.validateBaseUrl(baseUrl);
        URI endpoint = URI.create(validated);
        if (!(endpoint.getRawPath().isEmpty() || "/".equals(endpoint.getRawPath()))
                || endpoint.getRawQuery() != null
                || endpoint.getRawFragment() != null)
            throw new IllegalArgumentException("OKKI base URL must be an origin");
        this.baseUrl =
                validated.endsWith("/")
                        ? validated.substring(0, validated.length() - 1)
                        : validated;
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Okki endpoint or response size");
        this.byteLimit = maxResponseBytes;
        this.refresh =
                new ManifestCredentialRefreshDriver<>(
                        "Okki",
                        AUTHORIZATION,
                        OkkiCredentials.FIELDS,
                        transport,
                        Collections.emptyMap(),
                        Instant::now);
    }

    /** Load the connection's settings and bind its refresh-capable project credential provider. */
    public static OkkiClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "okki".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Okki connection is missing"));
        if (!"okki".equals(selected.getProvider()))
            throw new IllegalArgumentException("Okki connection provider differs");
        String base = "https://api-sandbox.xiaoman.cn";
        long timeout = 15000000000L;
        long limit = 1 << 20;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Okki API URL setting");
                    if (!value.textValue().isEmpty()) base = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Okki timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Okki response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Okki configuration field");
            }
        }
        AddressPolicy policy =
                "http".equalsIgnoreCase(URI.create(base).getScheme())
                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                        : AddressPolicy.PUBLIC_HTTPS;
        return new OkkiClient(
                OkkiCredentials.fromProject(project, connectionName),
                base,
                new ProviderHttpClient(Duration.ofNanos(timeout), policy),
                limit);
    }

    /** Bind the customer field dictionary Query to this connection. */
    public Query<ListCustomerFieldsInput, CustomerFields> listCustomerFields() {
        return new CustomerFieldQuery(this);
    }

    QueryDefinition definition() {
        try {
            QueryDefinition value =
                    JSON.treeToValue(
                            DEFINITIONS.required("listCustomerFields"), QueryDefinition.class);
            value.validate();
            return value;
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid generated OKKI definition", invalid);
        }
    }

    OkkiCredentials accessCredentials(Call call) throws IOException, InterruptedException {
        return Credentials.resolveCredential(credentials, call, refresh);
    }

    boolean canRefreshRejectedToken() {
        return credentials instanceof RejectedCredentialRefreshingProvider;
    }

    OkkiCredentials renewRejectedToken(Call call) throws IOException, InterruptedException {
        return Credentials.resolveCredentialAfterRejection(credentials, call, refresh);
    }

    ProviderHttpResponse requestFields(String token) throws IOException {
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", baseUrl + "/v1/company/fields?type=company")
                        .header("Accept", "application/json")
                        .header("Authorization", token)
                        .build());
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                OkkiClient.class.getResourceAsStream("/META-INF/dex-connectors/okki/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Okki resource", e);
        }
    }
}
