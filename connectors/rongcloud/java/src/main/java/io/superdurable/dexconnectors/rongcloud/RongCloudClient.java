// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rongcloud;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for RongCloud read-only queries. */
public final class RongCloudClient {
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

    /** App Key and App Secret resolved together for each provider call. */
    public static final class Credentials {
        private final String appKey;
        private final SecretString appSecret;

        /** Bind the application's key and secret without contacting RongCloud. */
        public Credentials(String appKey, SecretString appSecret) {
            this.appKey = Objects.requireNonNull(appKey);
            this.appSecret = Objects.requireNonNull(appSecret);
        }
    }

    /** Bind a call-time credential source and transport. The response bound is in bytes. */
    public RongCloudClient(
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

    /** Load the connection's settings and bind its project credential provider. */
    public static RongCloudClient fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /** Bind a project connection with an injected transport for network testing. */
    public static RongCloudClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static RongCloudClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "rongcloud".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("RongCloud connection is missing"));
        if (!"rongcloud".equals(selected.getProvider()))
            throw new IllegalArgumentException("RongCloud connection provider differs");
        long timeout = 10000000000L;
        long limit = 65536;
        String baseUrl = "https://api.rong-api.com";
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid RongCloud base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid RongCloud timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid RongCloud response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown RongCloud configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("rongcloud", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("app_key").isTextual()
                                    || !material.path("app_secret").isTextual())
                                throw new IllegalArgumentException("invalid credential fields");
                            return new Credentials(
                                    material.get("app_key").textValue(),
                                    new SecretString(material.get("app_secret").textValue()));
                        },
                        null);
        return new RongCloudClient(
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout), AddressPolicy.UNRESTRICTED)
                        : transport,
                limit,
                baseUrl);
    }

    /** Bind the read-only online status query. */
    public Query<CheckUserOnlineInput, CheckUserOnlineOutput> checkUserOnline() {
        return new CheckUserOnlineQuery(this, Clock.systemUTC(), RANDOM::nextBytes);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid RongCloud operation definition", error);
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
                || !resolved.appKey.matches("[!-~]{1,512}")
                || !resolved.appSecret.reveal().matches("[!-~]{1,512}"))
            throw new CredentialFailure();
        return resolved;
    }

    ProviderHttpResponse send(Credentials credentials, String userId, String nonce, long timestamp)
            throws IOException, InterruptedException {
        String signed = credentials.appSecret.reveal() + nonce + timestamp;
        byte[] signature;
        try {
            signature =
                    java.security.MessageDigest.getInstance("SHA-1")
                            .digest(signed.getBytes(java.nio.charset.StandardCharsets.UTF_8));
        } catch (java.security.NoSuchAlgorithmException missing) {
            throw new IllegalStateException("SHA-1 is unavailable", missing);
        }
        return transport.send(
                ProviderHttpRequest.newBuilder("POST", baseUrl + "/user/checkOnline.json")
                        .header("Accept", "application/json")
                        .header("Content-Type", "application/x-www-form-urlencoded")
                        .header("App-Key", credentials.appKey)
                        .header("Nonce", nonce)
                        .header("Timestamp", Long.toString(timestamp))
                        .header("Signature", hex(signature))
                        .body(
                                ("userId=" + userId)
                                        .getBytes(java.nio.charset.StandardCharsets.US_ASCII))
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
            super("RongCloud app credentials are unavailable or invalid");
        }
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                RongCloudClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/rongcloud/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid RongCloud resource", e);
        }
    }
}
