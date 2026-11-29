// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shixiseng;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Shixiseng read-only queries. */
public final class ShixisengClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<ShixisengCredentials> credentials;
    private final ProviderHttpTransport transport;
    private static final String ENDPOINT = "https://open.shixiseng.com/industry/list";
    private final Clock clock;
    private final long byteLimit;

    /** Bind a call-time credential source and transport. The response size limit is in bytes. */
    public ShixisengClient(
            Clock clock,
            CredentialProvider<ShixisengCredentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.clock = Objects.requireNonNull(clock);
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0 || maxResponseBytes > 16L * 1024 * 1024)
            throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ShixisengClient fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /** Bind a project connection with an injected transport for network testing. */
    public static ShixisengClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static ShixisengClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "shixiseng".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Shixiseng connection is missing"));
        if (!"shixiseng".equals(selected.getProvider()))
            throw new IllegalArgumentException("Shixiseng connection provider differs");
        long timeout = 15000000000L;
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
                        throw new IllegalArgumentException("Invalid Shixiseng timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Shixiseng response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Shixiseng configuration field");
            }
        }
        ProjectCredentialProvider<ShixisengCredentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("shixiseng", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("appID").isTextual()
                                    || !material.path("appSecret").isTextual())
                                throw new IllegalArgumentException(
                                        "invalid Shixiseng credential fields");
                            return new ShixisengCredentials(
                                    new SecretString(material.get("appID").asText()),
                                    new SecretString(material.get("appSecret").asText()));
                        },
                        null);
        return new ShixisengClient(
                Clock.systemUTC(),
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS)
                        : transport,
                limit);
    }

    /** Bind the read-only industry query. */
    public Query<ListIndustriesInput, ListIndustriesOutput> listIndustries() {
        return new ListIndustriesQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Shixiseng operation definition", error);
        }
    }

    ShixisengCredentials resolveCredentials(Call call) throws IOException, InterruptedException {
        ShixisengCredentials resolved;
        try {
            resolved = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (resolved == null
                || !validCredential(resolved.appID.reveal())
                || !validCredential(resolved.appSecret.reveal())) throw new CredentialFailure();
        return resolved;
    }

    private static boolean validCredential(String value) {
        return !value.isEmpty()
                && value.getBytes(java.nio.charset.StandardCharsets.UTF_8).length <= 1024
                && value.codePoints().noneMatch(c -> c < 32 || c == 127)
                && !isSpace(value.codePointAt(0))
                && !isSpace(value.codePointBefore(value.length()));
    }

    static boolean isSpace(int c) {
        return c >= 9 && c <= 13 || c == 32 || c == 0x85 || Character.isSpaceChar(c);
    }

    ProviderHttpRequest signedRequest(ShixisengCredentials credentials) {
        String timestamp = Long.toString(clock.instant().getEpochSecond());
        String authorization =
                Base64.getEncoder()
                        .encodeToString(
                                (credentials.appID.reveal() + ":" + timestamp)
                                        .getBytes(java.nio.charset.StandardCharsets.UTF_8));
        byte[] digest;
        try {
            digest =
                    java.security.MessageDigest.getInstance("MD5")
                            .digest(
                                    (credentials.appID.reveal()
                                                    + credentials.appSecret.reveal()
                                                    + timestamp)
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8));
        } catch (java.security.NoSuchAlgorithmException unavailable) {
            throw new IllegalStateException(
                    "MD5 is required for merchant authentication", unavailable);
        }
        StringBuilder signature = new StringBuilder(32);
        for (byte value : digest) signature.append(String.format(Locale.ROOT, "%02X", value & 255));
        return ProviderHttpRequest.newBuilder("GET", ENDPOINT + "?sign=" + signature)
                .header("Authorization", authorization)
                .header("Accept", "text/html")
                .build();
    }

    ProviderHttpResponse send(ProviderHttpRequest request)
            throws IOException, InterruptedException {
        return transport.send(request);
    }

    static final class CredentialFailure extends IOException {
        CredentialFailure() {
            super("Shixiseng credentials are unavailable or invalid");
        }
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                ShixisengClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/shixiseng/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Shixiseng resource", e);
        }
    }
}
