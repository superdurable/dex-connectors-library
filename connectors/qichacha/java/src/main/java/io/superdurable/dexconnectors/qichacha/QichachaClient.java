// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qichacha;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Qichacha read-only queries. */
public final class QichachaClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String DEFAULT_BASE_URL = "https://api.qichacha.com";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<QichachaCredentials> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final long byteLimit;
    private final Clock clock;

    /** Bind the default provider endpoint and resolve credentials for each read. */
    public QichachaClient(CredentialProvider<QichachaCredentials> credentials) {
        this(DEFAULT_BASE_URL, credentials);
    }

    private QichachaClient(String baseUrl, CredentialProvider<QichachaCredentials> credentials) {
        this(
                credentials,
                baseUrl,
                new ProviderHttpClient(Duration.ofSeconds(10), policy(baseUrl)),
                262144);
    }

    private static AddressPolicy policy(String baseUrl) {
        return ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl)
                        .startsWith("http://")
                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                : AddressPolicy.PUBLIC_HTTPS;
    }

    QichachaClient(
            CredentialProvider<QichachaCredentials> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this(credentials, baseUrl, transport, maxResponseBytes, Clock.systemUTC());
    }

    QichachaClient(
            CredentialProvider<QichachaCredentials> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            long maxResponseBytes,
            Clock clock) {
        this.clock = Objects.requireNonNull(clock);
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Qichacha endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static QichachaClient fromProject(LoadedProject project, String connectionName) {
        return fromProject(project, connectionName, DEFAULT_BASE_URL);
    }

    static QichachaClient fromProject(
            LoadedProject project, String connectionName, String baseUrl) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "qichacha".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Qichacha connection is missing"));
        if (!"qichacha".equals(selected.getProvider()))
            throw new IllegalArgumentException("Qichacha connection provider differs");
        long timeout = 10000000000L;
        long limit = 262144;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Qichacha API origin");
                    if (!value.textValue().isEmpty())
                        baseUrl = ProviderHttp.validateBaseUrl(value.textValue());
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Qichacha timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Qichacha response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Qichacha configuration field");
            }
        }
        ProjectCredentialProvider<QichachaCredentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("qichacha", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("app_key").isTextual()
                                    || !material.path("secret_key").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new QichachaCredentials(
                                    new SecretString(material.get("app_key").textValue()),
                                    new SecretString(material.get("secret_key").textValue()));
                        },
                        null);
        return new QichachaClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Read mainland enterprise registration details. */
    public Query<GetEnterpriseBasicDetailsInput, GetEnterpriseBasicDetailsOutput>
            getEnterpriseBasicDetails() {
        return new EnterpriseDetailsQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Qichacha operation definition", error);
        }
    }

    QichachaCredentials signingCredentials(Call call)
            throws InterruptedException, CredentialFailure {
        QichachaCredentials keys;
        try {
            keys = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (keys == null
                || !keys.appKey.reveal().matches("[!-~]{1,512}")
                || !keys.secretKey.reveal().matches("[!-~]{1,512}")) throw new CredentialFailure();
        return keys;
    }

    ProviderHttpResponse lookup(String keyword, QichachaCredentials keys)
            throws IOException, InterruptedException {
        String timestamp = Long.toString(clock.instant().getEpochSecond());
        Map<String, List<String>> query = new TreeMap<>();
        query.put("key", Collections.singletonList(keys.appKey.reveal()));
        query.put("keyword", Collections.singletonList(keyword));
        String path = "/ECIV4/GetBasicDetailsByName?" + ProviderHttp.encodeQueryValues(query);
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", baseUrl + path)
                        .header("Accept", "application/json")
                        .header("Timespan", timestamp)
                        .header("Token", signature(keys, timestamp))
                        .build());
    }

    private static String signature(QichachaCredentials keys, String timestamp) {
        try {
            // API 410 requires uppercase hexadecimal MD5 of the key, timestamp and secret in
            // sequence.
            java.security.MessageDigest digest = java.security.MessageDigest.getInstance("MD5");
            digest.update(
                    keys.appKey.reveal().getBytes(java.nio.charset.StandardCharsets.US_ASCII));
            digest.update(timestamp.getBytes(java.nio.charset.StandardCharsets.US_ASCII));
            byte[] signature =
                    digest.digest(
                            keys.secretKey
                                    .reveal()
                                    .getBytes(java.nio.charset.StandardCharsets.US_ASCII));
            char[] digits = "0123456789ABCDEF".toCharArray(),
                    output = new char[signature.length * 2];
            for (int i = 0; i < signature.length; i++) {
                output[2 * i] = digits[(signature[i] & 255) >>> 4];
                output[2 * i + 1] = digits[signature[i] & 15];
            }
            return new String(output);
        } catch (java.security.NoSuchAlgorithmException unavailable) {
            throw new IllegalStateException("Qichacha requires MD5 support", unavailable);
        }
    }

    static final class CredentialFailure extends IOException {}

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                QichachaClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/qichacha/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Qichacha resource", e);
        }
    }
}
