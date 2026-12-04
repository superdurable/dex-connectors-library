// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gowu;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Gowu read-only queries. */
public final class GowuClient {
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
        final String appKey;
        private final SecretString appSecret;

        /** Bind the application's key and secret without contacting Gowu. */
        public Credentials(String appKey, SecretString appSecret) {
            this.appKey = Objects.requireNonNull(appKey);
            this.appSecret = Objects.requireNonNull(appSecret);
        }
    }

    /** Bind a call-time credential source and transport. The response bound is in bytes. */
    public GowuClient(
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
    public static GowuClient fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /** Bind a project connection with an injected transport for network testing. */
    public static GowuClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static GowuClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "gowu".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Gowu connection is missing"));
        if (!"gowu".equals(selected.getProvider()))
            throw new IllegalArgumentException("Gowu connection provider differs");
        long timeout = 15000000000L;
        long limit = 262144;
        String baseUrl = "https://api.gowu.net";
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Gowu base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Gowu timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Gowu response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Gowu configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("gowu", connectionName),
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
        return new GowuClient(
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout), AddressPolicy.UNRESTRICTED)
                        : transport,
                limit,
                baseUrl);
    }

    /** Bind the read-only application information query. */
    public Query<GetAccessClientInput, AccessClientResult> getAccessClient() {
        return new GetAccessClientQuery(this, Clock.systemUTC(), RANDOM::nextBytes);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Gowu operation definition", error);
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
                || !validCredential(resolved.appKey, 128)
                || !validCredential(resolved.appSecret.reveal(), 2048))
            throw new CredentialFailure();
        return resolved;
    }

    private static boolean validCredential(String value, int limit) {
        if (value.isEmpty()
                || value.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > limit)
            return false;
        return !isSpace(value.codePointAt(0)) && !isSpace(value.codePointBefore(value.length()));
    }

    private static boolean isSpace(int code) {
        return code == 0x85 || (code >= 9 && code <= 13) || Character.isSpaceChar(code);
    }

    ProviderHttpResponse send(Credentials credentials, String nonce, long timestamp)
            throws IOException, InterruptedException {
        String canonical =
                "OCP-SIGN-V2\n"
                        + timestamp
                        + "\n"
                        + nonce
                        + "\n"
                        + "GET\n"
                        + "/v1/access-clients/me\n\n"
                        + "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\n";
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
                ProviderHttpRequest.newBuilder("GET", baseUrl + "/v1/access-clients/me")
                        .header("Accept", "application/json")
                        .header("X-App-Key", credentials.appKey)
                        .header("X-Sign-Version", "2")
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
            super("Gowu app credentials are unavailable or invalid");
        }
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                GowuClient.class.getResourceAsStream("/META-INF/dex-connectors/gowu/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Gowu resource", e);
        }
    }
}
