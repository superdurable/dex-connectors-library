// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jdlogistics;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for JDLogistics waybill trace queries. */
public final class JDLogisticsClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String BASE_URL = "https://api.jdl.com";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final Clock clock;
    private final CredentialProvider<Credentials> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final int byteLimit;

    /** Use the public API, a fifteen-second request timeout, and a 64 KiB response limit. */
    public JDLogisticsClient(CredentialProvider<Credentials> credentials) {
        this(
                credentials,
                BASE_URL,
                new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
                65536);
    }

    /**
     * Bind a configured API root, a caller-owned transport, and a positive response limit in bytes.
     */
    public JDLogisticsClient(
            CredentialProvider<Credentials> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this(credentials, baseUrl, transport, maxResponseBytes, Clock.systemUTC());
    }

    /** Supply the signing clock for reproducible provider requests. */
    public JDLogisticsClient(
            CredentialProvider<Credentials> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            int maxResponseBytes,
            Clock clock) {
        this.clock = Objects.requireNonNull(clock);
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl);
        java.net.URI endpoint = java.net.URI.create(this.baseUrl);
        String path = endpoint.getRawPath();
        if (endpoint.getRawQuery() != null
                || endpoint.getRawFragment() != null
                || !(path.isEmpty() || path.equals("/")))
            throw new IllegalArgumentException("Invalid JDLogistics gateway path");
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid JDLogistics endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static JDLogisticsClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "jdlogistics".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("JDLogistics connection is missing"));
        if (!"jdlogistics".equals(selected.getProvider()))
            throw new IllegalArgumentException("JDLogistics connection provider differs");
        long timeout = 15000000000L;
        String baseUrl = BASE_URL;
        int limit = 65536;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid JDLogistics base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid JDLogistics timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid JDLogistics response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown JDLogistics configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("jdlogistics", connectionName),
                        material -> {
                            if (material.size() != 4
                                    || !material.path("appKey").isTextual()
                                    || !material.path("appSecret").isTextual()
                                    || !material.path("accessToken").isTextual()
                                    || !material.path("customerCode").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new Credentials(
                                    material.path("appKey").textValue(),
                                    new SecretString(material.path("appSecret").textValue()),
                                    new SecretString(material.path("accessToken").textValue()),
                                    material.path("customerCode").textValue());
                        },
                        null);
        return new JDLogisticsClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Bind a read-only query for this provider's authorized waybills. */
    public Query<QueryWaybillTraceInput, WaybillTrace> queryWaybillTrace() {
        return new TraceQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid JDLogistics operation definition", error);
        }
    }

    ProviderHttpResponse send(Call call, QueryWaybillTraceInput input)
            throws IOException, InterruptedException {
        Credentials account;
        try {
            account = credentials.resolve(call);
        } catch (IOException | RuntimeException invalid) {
            throw new CredentialFailure();
        }
        if (account == null
                || !(printable(account.appKey, 4096)
                        && account.appSecret != null
                        && printable(account.appSecret.reveal(), 4096)
                        && account.accessToken != null
                        && printable(account.accessToken.reveal(), 4096)
                        && printable(account.customerCode, 32))) throw new CredentialFailure();
        return transport.send(SignedRequest.build(baseUrl, account, input, clock.instant()));
    }

    static boolean printable(String value, int limit) {
        return value != null
                && !value.isEmpty()
                && value.length() <= limit
                && value.chars().allMatch(c -> c >= 33 && c <= 126);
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
                JDLogisticsClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/jdlogistics/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid JDLogistics resource", e);
        }
    }
}
