// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tiankechat;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for TiankeChat read-only queries. */
public final class TiankeChatClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<Credentials> credentials;
    private final ProviderHttpTransport transport;
    private final long byteLimit;
    private final String baseUrl;
    private static final java.security.SecureRandom RANDOM = new java.security.SecureRandom();

    /** App ID and App Secret resolved together for each provider call. */
    public static final class Credentials {
        final String appId;
        private final SecretString appSecret;

        /** Bind the application's key and secret without contacting TiankeChat. */
        public Credentials(String appId, SecretString appSecret) {
            this.appId = Objects.requireNonNull(appId);
            this.appSecret = Objects.requireNonNull(appSecret);
        }
    }

    /** Bind a call-time credential source and transport. The response bound is in bytes. */
    public TiankeChatClient(
            CredentialProvider<Credentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes,
            String baseUrl) {
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl).replaceAll("/+$", "");
        if (!java.net.URI.create(this.baseUrl).getRawPath().isEmpty())
            throw new IllegalArgumentException("TiankeChat base URL requires an origin");
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static TiankeChatClient fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /** Bind a project connection with an injected transport for network testing. */
    public static TiankeChatClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static TiankeChatClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "tiankechat".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "TiankeChat connection is missing"));
        if (!"tiankechat".equals(selected.getProvider()))
            throw new IllegalArgumentException("TiankeChat connection provider differs");
        long timeout = 10000000000L;
        long limit = 2097152;
        String baseUrl = "https://chat.open-code.cn";
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid TiankeChat base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid TiankeChat timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid TiankeChat response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown TiankeChat configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("tiankechat", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("app_id").isTextual()
                                    || !material.path("app_secret").isTextual())
                                throw new IllegalArgumentException("invalid credential fields");
                            return new Credentials(
                                    material.get("app_id").textValue(),
                                    new SecretString(material.get("app_secret").textValue()));
                        },
                        null);
        return new TiankeChatClient(
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout),
                                baseUrl.startsWith("http://")
                                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                        : AddressPolicy.PUBLIC_HTTPS)
                        : transport,
                limit,
                baseUrl);
    }

    /** Bind the read-only knowledge entry metadata query. */
    public Query<ListKnowledgeEntriesInput, ListKnowledgeEntriesOutput> listKnowledgeEntries() {
        return new ListKnowledgeEntriesQuery(this, Clock.systemUTC(), RANDOM::nextBytes);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid TiankeChat operation definition", error);
        }
    }

    Credentials resolveCredentials(Call call) throws IOException, InterruptedException {
        Credentials resolved;
        try {
            resolved = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (resolved == null
                || !(resolved.appId.startsWith("ap_") || resolved.appId.startsWith("sb_"))
                || !validCredential(resolved.appId, 128)
                || !resolved.appSecret.reveal().startsWith("tks_")
                || !validCredential(resolved.appSecret.reveal(), 512))
            throw new CredentialFailure();
        return resolved;
    }

    private static boolean validCredential(String value, int limit) {
        return !value.isEmpty()
                && value.length() <= limit
                && value.chars().allMatch(c -> c >= 33 && c <= 126);
    }

    ProviderHttpResponse send(Credentials credentials, String nonce, long timestamp, String path)
            throws IOException, InterruptedException {
        String canonical = String.join("\n", Long.toString(timestamp), nonce, "GET", path, "");
        byte[] signature;
        try {
            javax.crypto.Mac signer = javax.crypto.Mac.getInstance("HmacSHA256");
            signer.init(
                    new javax.crypto.spec.SecretKeySpec(
                            credentials
                                    .appSecret
                                    .reveal()
                                    .getBytes(java.nio.charset.StandardCharsets.UTF_8),
                            "HmacSHA256"));
            signature = signer.doFinal(canonical.getBytes(java.nio.charset.StandardCharsets.UTF_8));
        } catch (java.security.GeneralSecurityException missing) {
            throw new IllegalStateException("HMAC-SHA256 unavailable", missing);
        }
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", baseUrl + path)
                        .header("Accept", "application/json")
                        .header("X-App-Id", credentials.appId)
                        .header("X-Signature", hex(signature))
                        .header("X-Nonce", nonce)
                        .header("X-Timestamp", Long.toString(timestamp))
                        .build());
    }

    static String hex(byte[] bytes) {
        StringBuilder encoded = new StringBuilder(bytes.length * 2);
        for (byte value : bytes) {
            encoded.append(Character.forDigit((value & 255) >>> 4, 16));
            encoded.append(Character.forDigit(value & 15, 16));
        }
        return encoded.toString();
    }

    static final class CredentialFailure extends IOException {
        CredentialFailure() {
            super("TiankeChat app credentials are unavailable or invalid");
        }
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                TiankeChatClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/tiankechat/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid TiankeChat resource", e);
        }
    }
}
