// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oppo;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Oppo read-only queries. */
public final class OppoClient {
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
        final SecretString appKey;
        final SecretString masterSecret;

        /** Bind the two credential values resolved for the current call. */
        public Credentials(SecretString appKey, SecretString masterSecret) {
            this.appKey = Objects.requireNonNull(appKey);
            this.masterSecret = Objects.requireNonNull(masterSecret);
        }
    }

    /** Bind a call-time credential source and transport. The response bound is in bytes. */
    public OppoClient(
            CredentialProvider<Credentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0 || maxResponseBytes > (16L << 20))
            throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static OppoClient fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /** Bind a project connection with an injected transport for network testing. */
    public static OppoClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static OppoClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "oppo".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Oppo connection is missing"));
        if (!"oppo".equals(selected.getProvider()))
            throw new IllegalArgumentException("Oppo connection provider differs");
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
                        throw new IllegalArgumentException("Invalid Oppo timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Oppo response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Oppo configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("oppo", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("appKey").isTextual()
                                    || !material.path("masterSecret").isTextual())
                                throw new IllegalArgumentException("invalid credential fields");
                            return new Credentials(
                                    new SecretString(material.get("appKey").textValue()),
                                    new SecretString(material.get("masterSecret").textValue()));
                        },
                        null);
        return new OppoClient(
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS)
                        : transport,
                limit);
    }

    /** Bind the read-only daily push quota query. */
    public Query<GetPushQuotaInput, GetPushQuotaOutput> getPushQuota() {
        return new GetPushQuotaQuery(this, Clock.systemUTC());
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Oppo operation definition", error);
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

    static boolean validCredential(SecretString secret) {
        String value = secret.reveal();
        if (value.isEmpty()
                || value.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 1024)
            return false;
        return !edgeSpace(value.codePointAt(0))
                && !edgeSpace(value.codePointBefore(value.length()))
                && value.codePoints().noneMatch(c -> c < 32 || c == 127);
    }

    private static boolean edgeSpace(int c) {
        return c == 0x85 || Character.isWhitespace(c) || Character.isSpaceChar(c);
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                OppoClient.class.getResourceAsStream("/META-INF/dex-connectors/oppo/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Oppo resource", e);
        }
    }
}
