// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rabbitmq;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

/** Shared binding for RabbitMQ queue inspection and exchange publishing. */
public final class RabbitMQClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<RabbitMQCredentials> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final long byteLimit;

    /**
     * Bind a configured API root, a caller-owned transport, and a positive response limit in bytes.
     */
    public RabbitMQClient(
            CredentialProvider<RabbitMQCredentials> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl).replaceAll("/+$", "");
        if (!java.net.URI.create(this.baseUrl).getRawPath().isEmpty() || maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid RabbitMQ endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static RabbitMQClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "rabbitmq".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "RabbitMQ connection is missing"));
        if (!"rabbitmq".equals(selected.getProvider()))
            throw new IllegalArgumentException("RabbitMQ connection provider differs");
        long timeout = 15000000000L;
        String baseUrl = "";
        long limit = 1048576;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "managementUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid RabbitMQ base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid RabbitMQ timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid RabbitMQ response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown RabbitMQ configuration field");
            }
        }
        ProjectCredentialProvider<RabbitMQCredentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("rabbitmq", connectionName),
                        material -> {
                            JsonNode username = material.path("username"),
                                    password = material.path("password");
                            if (material.size() != 2
                                    || !username.isTextual()
                                    || !password.isTextual())
                                throw new IllegalArgumentException("Invalid RabbitMQ credentials");
                            return new RabbitMQCredentials(
                                    username.textValue(), new SecretString(password.textValue()));
                        },
                        null);
        return new RabbitMQClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout), AddressPolicy.PRIVATE_NETWORK_HTTP),
                limit);
    }

    /** Inspect the selected queue's counters and state. */
    public Query<GetQueueMetricsInput, QueueMetrics> getQueueMetrics() {
        return new GetQueueMetricsOperation(this);
    }

    /** Queue one message with a durable send budget. */
    public Mutation<PublishMessageInput, PublishedMessage> publishMessage() {
        return new PublishMessageOperation(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid RabbitMQ operation definition", error);
        }
    }

    ProviderHttpRequest request(Call call, String method, String path, byte[] body)
            throws CredentialFailure, InterruptedException {
        RabbitMQCredentials material;
        try {
            material = credentials.resolve(call);
        } catch (IOException | RuntimeException error) {
            throw new CredentialFailure();
        }
        if (material == null
                || !ProviderHttp.isHeaderSafeCredential(material.username)
                || material.username.contains(":")
                || !ProviderHttp.isHeaderSafeCredential(material.password.reveal()))
            throw new CredentialFailure();
        String basic =
                Base64.getEncoder()
                        .encodeToString(
                                (material.username + ":" + material.password.reveal())
                                        .getBytes(StandardCharsets.US_ASCII));
        ProviderHttpRequest.Builder request =
                ProviderHttpRequest.newBuilder(method, baseUrl + path)
                        .header("Accept", "application/json")
                        .header("Authorization", "Basic " + basic);
        if (body != null) request.header("Content-Type", "application/json").body(body);
        return request.build();
    }

    ProviderHttpResponse send(ProviderHttpRequest request)
            throws IOException, InterruptedException {
        return transport.send(request);
    }

    static boolean bounded(String value, int bytes) {
        return value.length() <= bytes
                && StandardCharsets.UTF_8.newEncoder().canEncode(value)
                && value.getBytes(StandardCharsets.UTF_8).length <= bytes;
    }

    static boolean identity(String value) {
        return !value.isEmpty()
                && bounded(value, 255)
                && value.codePoints().noneMatch(Character::isISOControl);
    }

    static String segment(String value) {
        StringBuilder path = new StringBuilder();
        String digits = "0123456789ABCDEF";
        for (byte octet : value.getBytes(StandardCharsets.UTF_8)) {
            int b = octet & 255;
            if (b >= 'a' && b <= 'z'
                    || b >= 'A' && b <= 'Z'
                    || b >= '0' && b <= '9'
                    || "-_.~$&+:=@".indexOf(b) >= 0) path.append((char) b);
            else path.append('%').append(digits.charAt(b / 16)).append(digits.charAt(b % 16));
        }
        return path.toString();
    }

    static final class CredentialFailure extends IOException {}

    static Duration retryDelay(ProviderHttpResponse response) {
        return ProviderHttp.parseRetryAfter(
                response.getHeaders().first("Retry-After"), Instant.now());
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                RabbitMQClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/rabbitmq/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid RabbitMQ resource", e);
        }
    }
}
