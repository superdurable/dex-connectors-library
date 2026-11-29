// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.douyin;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Douyin read-only queries. */
public final class DouyinClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String TOKEN_URL = "https://open.douyin.com/oauth/client_token/";
    private static final String REPORT_URL =
            "https://open.douyin.com/api/platform/v2/data_analysis/query_behavior_data/";
    private final Map<String, CachedToken> tokens = new HashMap<>();
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<Credentials> credentials;
    private final ProviderHttpTransport transport;
    private final long byteLimit;
    private final Clock clock;

    /** Douyin account identity and its client secret, resolved together on each attempt. */
    public static final class Credentials {
        private final String clientKey;
        private final SecretString clientSecret;

        /** Bind the mini app’s client key and secret from Dex Web Connections. */
        public Credentials(String clientKey, SecretString clientSecret) {
            this.clientKey = Objects.requireNonNull(clientKey);
            this.clientSecret = Objects.requireNonNull(clientSecret);
        }

        String fingerprint() {
            try {
                java.security.MessageDigest hash =
                        java.security.MessageDigest.getInstance("SHA-256");
                hash.update(clientKey.getBytes(java.nio.charset.StandardCharsets.US_ASCII));
                hash.update((byte) 0);
                return Base64.getEncoder()
                        .encodeToString(
                                hash.digest(
                                        clientSecret
                                                .reveal()
                                                .getBytes(
                                                        java.nio.charset.StandardCharsets
                                                                .US_ASCII)));
            } catch (java.security.NoSuchAlgorithmException impossible) {
                throw new AssertionError(impossible);
            }
        }
    }

    /** Bind the default provider endpoint and resolve credentials for each read. */
    public DouyinClient(CredentialProvider<Credentials> credentials) {
        this(
                credentials,
                new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
                1048576,
                Clock.systemUTC());
    }

    DouyinClient(
            CredentialProvider<Credentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes,
            Clock clock) {
        this.clock = Objects.requireNonNull(clock);
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0 || maxResponseBytes > (16L << 20))
            throw new IllegalArgumentException("Invalid Douyin endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static DouyinClient fromProject(LoadedProject project, String connectionName) {
        return fromProject(project, connectionName, null);
    }

    static DouyinClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "douyin".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Douyin connection is missing"));
        if (!"douyin".equals(selected.getProvider()))
            throw new IllegalArgumentException("Douyin connection provider differs");
        long timeout = 10_000_000_000L;
        long limit = 1048576;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Douyin timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Douyin response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Douyin configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("douyin", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("clientKey").isTextual()
                                    || !material.path("clientSecret").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new Credentials(
                                    material.get("clientKey").textValue(),
                                    new SecretString(material.get("clientSecret").textValue()));
                        },
                        null);
        return new DouyinClient(
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS)
                        : transport,
                limit,
                Clock.systemUTC());
    }

    /** Read aggregate mini app activity for one completed reporting day. */
    public Query<GetBehaviorSummaryInput, GetBehaviorSummaryOutput> getBehaviorSummary() {
        return new BehaviorSummaryQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Douyin operation definition", error);
        }
    }

    Credentials account(Call call) throws CredentialFailure, InterruptedException {
        Credentials account;
        try {
            account = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (account == null
                || !account.clientKey.matches("[!-~]{1,1024}")
                || !account.clientSecret.reveal().matches("[!-~]{1,1024}"))
            throw new CredentialFailure();
        return account;
    }

    Instant now() {
        return clock.instant();
    }

    synchronized String tokenFor(Credentials account)
            throws IOException, InterruptedException, BehaviorSummaryQuery.Rejected {
        String key = account.fingerprint();
        CachedToken cached = tokens.get(key);
        if (cached != null && now().plusSeconds(60).isBefore(cached.expiresAt)) return cached.value;
        byte[] body =
                JSON.writeValueAsBytes(
                        JSON.createObjectNode()
                                .put("grant_type", "client_credential")
                                .put("client_key", account.clientKey)
                                .put("client_secret", account.clientSecret.reveal()));
        ProviderHttpRequest request =
                ProviderHttpRequest.newBuilder("POST", TOKEN_URL)
                        .header("Content-Type", "application/json")
                        .header("Accept", "application/json")
                        .body(body)
                        .build();
        CachedToken fresh = BehaviorSummaryQuery.decodeToken(exchange(request), clock);
        tokens.put(key, fresh);
        return fresh.value;
    }

    synchronized void forgetToken(Credentials account, String rejected) {
        String key = account.fingerprint();
        CachedToken current = tokens.get(key);
        if (current != null && current.value.equals(rejected)) tokens.remove(key);
    }

    JsonNode report(String token, long start)
            throws IOException, InterruptedException, BehaviorSummaryQuery.Rejected {
        return exchange(
                ProviderHttpRequest.newBuilder(
                                "GET",
                                REPORT_URL
                                        + "?end_time="
                                        + (start + 86399)
                                        + "&start_time="
                                        + start)
                        .header("Accept", "application/json")
                        .header("Access-Token", token)
                        .build());
    }

    private JsonNode exchange(ProviderHttpRequest request)
            throws IOException, InterruptedException, BehaviorSummaryQuery.Rejected {
        try (ProviderHttpResponse response = transport.send(request)) {
            int status = response.getStatusCode();
            if (status != 200)
                throw BehaviorSummaryQuery.httpStatus(
                        status,
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), now()));
            byte[] body;
            try {
                body = response.readBoundedBody(byteLimit);
            } catch (BodyTooLargeException large) {
                throw BehaviorSummaryQuery.tooLarge();
            }
            try {
                return JSON.readTree(new String(body, java.nio.charset.StandardCharsets.UTF_8));
            } catch (IOException invalid) {
                throw BehaviorSummaryQuery.protocol();
            }
        }
    }

    static final class CachedToken {
        final String value;
        final Instant expiresAt;

        CachedToken(String value, Instant expiresAt) {
            this.value = value;
            this.expiresAt = expiresAt;
        }
    }

    static final class CredentialFailure extends IOException {}

    private static JsonNode readResource(String name) {
        try (InputStream in =
                DouyinClient.class.getResourceAsStream("/META-INF/dex-connectors/douyin/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Douyin resource", e);
        }
    }
}
