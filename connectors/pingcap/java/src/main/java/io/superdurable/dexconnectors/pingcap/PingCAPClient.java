// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pingcap;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for PingCAP cloud catalog Queries. */
public final class PingCAPClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    final CredentialProvider<Credentials> credentials;
    final ProviderHttpTransport transport;
    final long byteLimit;
    final String baseUrl;

    /** Secret fields resolved together for a provider call. */
    public static final class Credentials {
        final SecretString publicKey;
        final SecretString privateKey;

        /**
         * Bind provider-issued credentials without contacting the service.
         *
         * @param publicKey Secret from the public_key field.
         * @param privateKey Secret from the private_key field.
         */
        public Credentials(SecretString publicKey, SecretString privateKey) {
            this.publicKey = Objects.requireNonNull(publicKey);
            this.privateKey = Objects.requireNonNull(privateKey);
        }
    }

    /**
     * Bind a call-time credential source and transport. The response bound is in bytes.
     *
     * @param credentials Resolves all provider credentials together at each call.
     * @param transport Bounded provider transport.
     * @param maxResponseBytes Positive maximum size of a response body in bytes.
     * @param baseUrl PingCAP API root for this environment.
     */
    public PingCAPClient(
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

    /**
     * Load the connection's settings and bind its project credential provider.
     *
     * @param project Loaded Dex project configuration snapshot.
     * @param connectionName Named PingCAP connection in the project.
     * @return Client that resolves the current stored secret for each request.
     */
    public static PingCAPClient fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /**
     * Bind project settings and credentials to an injected HTTP transport.
     *
     * @param project Loaded project.
     * @param connectionName Named provider connection.
     * @param transport Transport for every request including the Digest retry.
     * @return Configured provider client.
     */
    public static PingCAPClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static PingCAPClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "pingcap".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "PingCAP connection is missing"));
        if (!"pingcap".equals(selected.getProvider()))
            throw new IllegalArgumentException("PingCAP connection provider differs");
        long timeout = 10000000000L;
        long limit = 262144;
        String baseUrl = "https://api.tidbcloud.com";
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid PingCAP base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid PingCAP timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid PingCAP response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown PingCAP configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("pingcap", connectionName),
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
        return new PingCAPClient(
                provider,
                transport != null
                        ? transport
                        : new ProviderHttpClient(
                                Duration.ofNanos(timeout),
                                baseUrl.startsWith("http://")
                                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                        : AddressPolicy.PUBLIC_HTTPS),
                limit,
                baseUrl);
    }

    private static final java.security.SecureRandom RANDOM = new java.security.SecureRandom();

    /**
     * List one page of projects visible to the TiDB Cloud key.
     *
     * @return Query that completes at most one Digest challenge per invocation.
     */
    public Query<ListProjectsInput, ListProjectsOutput> listProjects() {
        return new ListProjectsOperation(
                this,
                Instant::now,
                () -> {
                    byte[] bytes = new byte[16];
                    RANDOM.nextBytes(bytes);
                    return bytes;
                });
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid PingCAP operation definition", error);
        }
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                PingCAPClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/pingcap/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid PingCAP resource", e);
        }
    }
}
