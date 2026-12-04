// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.ucloud;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for UCloud read-only queries. */
public final class UCloudClient {
    static final String ORIGIN = "https://api.ucloud.cn";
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
        final SecretString publicKey;
        final SecretString privateKey;

        /** Bind the two credential values resolved for the current call. */
        public Credentials(SecretString publicKey, SecretString privateKey) {
            this.publicKey = Objects.requireNonNull(publicKey);
            this.privateKey = Objects.requireNonNull(privateKey);
        }
    }

    /** Bind a call-time credential source and transport. The response bound is in bytes. */
    public UCloudClient(
            CredentialProvider<Credentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this(ORIGIN, credentials, transport, maxResponseBytes);
    }

    private UCloudClient(
            String origin,
            CredentialProvider<Credentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.origin = java.net.URI.create(origin).getRawPath().isEmpty() ? origin + "/" : origin;
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static UCloudClient fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /** Bind a project connection with an injected transport for network testing. */
    public static UCloudClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static UCloudClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "ucloud".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("UCloud connection is missing"));
        if (!"ucloud".equals(selected.getProvider()))
            throw new IllegalArgumentException("UCloud connection provider differs");
        long timeout = 10000000000L;
        String origin = ORIGIN;
        long limit = 262144;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid UCloud API origin");
                    String text = value.textValue();
                    if (text.isEmpty()) break;
                    origin = ProviderHttp.validateBaseUrl(text);
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid UCloud timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid UCloud response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown UCloud configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("ucloud", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("public_key").isTextual()
                                    || !material.path("private_key").isTextual())
                                throw new IllegalArgumentException("invalid credential fields");
                            return new Credentials(
                                    new SecretString(material.get("public_key").textValue()),
                                    new SecretString(material.get("private_key").textValue()));
                        },
                        null);
        return new UCloudClient(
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

    /** Bind the read-only region list query. */
    public Query<GetRegionInput, GetRegionOutput> getRegion() {
        return new GetRegionQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid UCloud operation definition", error);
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
                && value.length() <= 512
                && value.chars().allMatch(c -> c > 32 && c < 127);
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                UCloudClient.class.getResourceAsStream("/META-INF/dex-connectors/ucloud/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid UCloud resource", e);
        }
    }
}
