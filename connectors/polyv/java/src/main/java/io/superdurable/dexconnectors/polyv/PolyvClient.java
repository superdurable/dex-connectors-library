// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.polyv;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Polyv read-only queries. */
public final class PolyvClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String DEFAULT_BASE_URL = "https://api.polyv.net";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<Credentials> credentials;
    private final ProviderHttpTransport transport;
    private final long byteLimit;
    private final Clock clock;

    /** Polyv account identity and its private signing secret, resolved together on each attempt. */
    public static final class Credentials {
        private final String appId;
        private final SecretString appSecret;

        /** Bind the account's AppId and AppSecret from Dex Web Connections. */
        public Credentials(String appId, SecretString appSecret) {
            this.appId = Objects.requireNonNull(appId);
            this.appSecret = Objects.requireNonNull(appSecret);
        }

        boolean reflectedIn(String channelId) {
            return channelId.contains(appSecret.reveal());
        }
    }

    /** Bind the default provider endpoint and resolve credentials for each read. */
    public PolyvClient(CredentialProvider<Credentials> credentials) {
        this(
                credentials,
                new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
                2097152,
                Clock.systemUTC());
    }

    PolyvClient(
            CredentialProvider<Credentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes,
            Clock clock) {
        this.clock = Objects.requireNonNull(clock);
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Polyv endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static PolyvClient fromProject(LoadedProject project, String connectionName) {
        return fromProject(project, connectionName, null);
    }

    static PolyvClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "polyv".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Polyv connection is missing"));
        if (!"polyv".equals(selected.getProvider()))
            throw new IllegalArgumentException("Polyv connection provider differs");
        long timeout = 10_000_000_000L;
        long limit = 2097152;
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
                        throw new IllegalArgumentException("Invalid Polyv timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Polyv response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Polyv configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("polyv", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("app_id").isTextual()
                                    || !material.path("app_secret").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new Credentials(
                                    material.get("app_id").textValue(),
                                    new SecretString(material.get("app_secret").textValue()));
                        },
                        null);
        return new PolyvClient(
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS)
                        : transport,
                limit,
                Clock.systemUTC());
    }

    /** List live channel IDs available to the account. */
    public Query<ListChannelsInput, ListChannelsOutput> listChannels() {
        return new ChannelQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Polyv operation definition", error);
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
                || !account.appId.matches("[!-~]{1,512}")
                || !account.appSecret.reveal().matches("[!-~]{1,512}"))
            throw new CredentialFailure();
        return account;
    }

    ProviderHttpResponse list(Credentials account) throws IOException, InterruptedException {
        String timestamp = Long.toString(clock.millis());
        String secret = account.appSecret.reveal();
        String material = secret + "appId" + account.appId + "timestamp" + timestamp + secret;
        byte[] digest;
        try {
            digest =
                    java.security.MessageDigest.getInstance("MD5")
                            .digest(material.getBytes(java.nio.charset.StandardCharsets.UTF_8));
        } catch (java.security.NoSuchAlgorithmException missing) {
            throw new IllegalStateException("Polyv signing requires MD5", missing);
        }
        StringBuilder signature = new StringBuilder(32);
        for (byte value : digest) signature.append(String.format(Locale.ROOT, "%02X", value & 255));
        String appId =
                java.net.URLEncoder.encode(account.appId, "UTF-8")
                        .replace("*", "%2A")
                        .replace("%7E", "~");
        String url =
                DEFAULT_BASE_URL
                        + "/live/v3/user/channels?appId="
                        + appId
                        + "&sign="
                        + signature
                        + "&timestamp="
                        + timestamp;
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", url)
                        .header("Accept", "application/json")
                        .build());
    }

    static final class CredentialFailure extends IOException {}

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                PolyvClient.class.getResourceAsStream("/META-INF/dex-connectors/polyv/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Polyv resource", e);
        }
    }
}
