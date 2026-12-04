// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zego;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Zego read-only queries. */
public final class ZegoClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<Credentials> credentials;
    private final ProviderHttpTransport transport;
    private final long byteLimit;
    private static final java.security.SecureRandom RANDOM = new java.security.SecureRandom();

    /** App ID and ServerSecret resolved together for each provider call. */
    public static final class Credentials {
        private final String appId;
        private final SecretString serverSecret;

        /** Bind the application's key and secret without contacting Zego. */
        public Credentials(String appId, SecretString serverSecret) {
            this.appId = Objects.requireNonNull(appId);
            this.serverSecret = Objects.requireNonNull(serverSecret);
        }
    }

    /** Bind a call-time credential source and transport. The response bound is in bytes. */
    public ZegoClient(
            CredentialProvider<Credentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes < 0 || maxResponseBytes > (16L << 20))
            throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes == 0 ? 1L << 20 : maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ZegoClient fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /** Bind a project connection with an injected transport for network testing. */
    public static ZegoClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static ZegoClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "zego".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Zego connection is missing"));
        if (!"zego".equals(selected.getProvider()))
            throw new IllegalArgumentException("Zego connection provider differs");
        long timeout = 10000000000L;
        long limit = 1L << 20;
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
                        throw new IllegalArgumentException("Invalid Zego timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Zego response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Zego configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("zego", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("appId").isTextual()
                                    || !material.path("serverSecret").isTextual())
                                throw new IllegalArgumentException("invalid credential fields");
                            return new Credentials(
                                    material.get("appId").textValue(),
                                    new SecretString(material.get("serverSecret").textValue()));
                        },
                        null);
        return new ZegoClient(
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS)
                        : transport,
                limit);
    }

    /** Bind the read-only room member count query. */
    public Query<GetRoomUserCountInput, GetRoomUserCountOutput> getRoomUserCount() {
        return new GetRoomUserCountQuery(this, Clock.systemUTC(), RANDOM::nextBytes);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Zego operation definition", error);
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
                || !resolved.appId.matches("[1-9][0-9]{0,9}")
                || Long.parseLong(resolved.appId) > 0xffffffffL
                || !resolved.serverSecret.reveal().matches("[!-~]{1,1024}"))
            throw new CredentialFailure();
        return resolved;
    }

    ProviderHttpResponse send(Credentials credentials, String roomId, String nonce, long timestamp)
            throws IOException, InterruptedException {
        String signed = credentials.appId + nonce + credentials.serverSecret.reveal() + timestamp;
        byte[] signature;
        try {
            signature =
                    java.security.MessageDigest.getInstance("MD5")
                            .digest(signed.getBytes(java.nio.charset.StandardCharsets.UTF_8));
        } catch (java.security.NoSuchAlgorithmException missing) {
            throw new IllegalStateException("MD5 is unavailable", missing);
        }
        String encodedRoom = java.net.URLEncoder.encode(roomId, "UTF-8").replace("%7E", "~");
        String url =
                "https://zim-api.zego.im/?Action=QueryRoomUserList&AppId="
                        + credentials.appId
                        + "&Limit=1&RoomId="
                        + encodedRoom
                        + "&Signature="
                        + hex(signature)
                        + "&SignatureNonce="
                        + nonce
                        + "&SignatureVersion=2.0&Timestamp="
                        + timestamp;
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", url)
                        .header("Accept", "application/json")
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
            super("Zego app credentials are unavailable or invalid");
        }
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                ZegoClient.class.getResourceAsStream("/META-INF/dex-connectors/zego/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Zego resource", e);
        }
    }
}
