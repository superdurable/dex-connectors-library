// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qingcloud;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for QingCloud read-only queries. */
public final class QingCloudClient {
    static final String ORIGIN = "https://api.qingcloud.com";
    final String origin;
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(MapperFeature.ACCEPT_CASE_INSENSITIVE_PROPERTIES)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
                    .disable(MapperFeature.ALLOW_COERCION_OF_SCALARS)
                    .disable(
                            DeserializationFeature.ACCEPT_FLOAT_AS_INT,
                            DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES);

    static {
        com.fasterxml.jackson.databind.cfg.MutableCoercionConfig strings =
                JSON.coercionConfigFor(com.fasterxml.jackson.databind.type.LogicalType.Textual);
        for (com.fasterxml.jackson.databind.cfg.CoercionInputShape shape :
                new com.fasterxml.jackson.databind.cfg.CoercionInputShape[] {
                    com.fasterxml.jackson.databind.cfg.CoercionInputShape.Integer,
                    com.fasterxml.jackson.databind.cfg.CoercionInputShape.Float,
                    com.fasterxml.jackson.databind.cfg.CoercionInputShape.Boolean
                }) {
            strings.setCoercion(shape, com.fasterxml.jackson.databind.cfg.CoercionAction.Fail);
        }
    }

    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<Credentials> credentials;
    private final ProviderHttpTransport transport;
    private final long byteLimit;

    /** The two private credential fields required by the provider. */
    public static final class Credentials {
        final String accessKeyId;
        final SecretString secretAccessKey;

        /** Bind the two credential values resolved for the current call. */
        public Credentials(String accessKeyId, SecretString secretAccessKey) {
            this.accessKeyId = Objects.requireNonNull(accessKeyId);
            this.secretAccessKey = Objects.requireNonNull(secretAccessKey);
        }
    }

    /** Bind a call-time credential source and transport. The response bound is in bytes. */
    public QingCloudClient(
            CredentialProvider<Credentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this(ORIGIN, credentials, transport, maxResponseBytes);
    }

    private QingCloudClient(
            String origin,
            CredentialProvider<Credentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        if (!java.net.URI.create(origin).getRawPath().isEmpty())
            throw new IllegalArgumentException("QingCloud API URL must be a host root");
        this.origin = origin;
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static QingCloudClient fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /** Bind a project connection with an injected transport for network testing. */
    public static QingCloudClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static QingCloudClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "qingcloud".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "QingCloud connection is missing"));
        if (!"qingcloud".equals(selected.getProvider()))
            throw new IllegalArgumentException("QingCloud connection provider differs");
        long timeout = 15000000000L;
        String origin = ORIGIN;
        long limit = 65536;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid QingCloud API origin");
                    String text = value.textValue();
                    if (text.isEmpty()) break;
                    origin = ProviderHttp.validateBaseUrl(text);
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid QingCloud timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid QingCloud response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown QingCloud configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("qingcloud", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("accessKeyId").isTextual()
                                    || !material.path("secretAccessKey").isTextual())
                                throw new IllegalArgumentException("invalid credential fields");
                            return new Credentials(
                                    material.get("accessKeyId").textValue(),
                                    new SecretString(material.get("secretAccessKey").textValue()));
                        },
                        null);
        return new QingCloudClient(
                origin,
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout),
                                origin.startsWith("http://")
                                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                        : AddressPolicy.PUBLIC_HTTPS)
                        : transport,
                limit);
    }

    /** Bind the read-only zone list query. */
    public Query<DescribeZonesInput, ZonesPage> describeZones() {
        return new DescribeZonesQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid QingCloud operation definition", error);
        }
    }

    Credentials resolve(Call call) throws InterruptedException {
        try {
            return credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            return null;
        }
    }

    ProviderHttpResponse send(ProviderHttpRequest request)
            throws IOException, InterruptedException {
        return transport.send(request);
    }

    static boolean validCredential(String value) {
        return value != null
                && !value.isEmpty()
                && value.length() <= 128
                && value.chars().allMatch(c -> c > 32 && c < 127);
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                QingCloudClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/qingcloud/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid QingCloud resource", e);
        }
    }
}
