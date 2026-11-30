// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oceanbase;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for OceanBase cloud catalog Queries. */
public final class OceanBaseClient {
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
        final SecretString accessKeyId;
        final SecretString accessKeySecret;
        final SecretString projectId;

        /**
         * Bind provider-issued credentials without contacting the service.
         *
         * @param accessKeyId Secret from the access_key_id field.
         * @param accessKeySecret Secret from the access_key_secret field.
         * @param projectId Secret from the project_id field.
         */
        public Credentials(
                SecretString accessKeyId, SecretString accessKeySecret, SecretString projectId) {
            this.accessKeyId = Objects.requireNonNull(accessKeyId);
            this.accessKeySecret = Objects.requireNonNull(accessKeySecret);
            this.projectId = Objects.requireNonNull(projectId);
        }
    }

    /**
     * Bind a call-time credential source and transport. The response bound is in bytes.
     *
     * @param credentials Resolves all provider credentials together at each call.
     * @param transport Bounded provider transport.
     * @param maxResponseBytes Maximum response size, from one byte through 16 MiB.
     * @param baseUrl Official domestic or international OceanBase HTTPS origin.
     */
    public OceanBaseClient(
            CredentialProvider<Credentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes,
            String baseUrl) {
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl).replaceAll("/+$", "");
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (!Arrays.asList("https://api-cloud.oceanbase.com", "https://api-cloud-cn.oceanbase.com")
                .contains(baseUrl)) throw new IllegalArgumentException("invalid OceanBase origin");
        if (maxResponseBytes <= 0 || maxResponseBytes > 16L << 20)
            throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes;
    }

    /**
     * Load the connection's settings and bind its project credential provider.
     *
     * @param project Loaded Dex project configuration snapshot.
     * @param connectionName Named OceanBase connection in the project.
     * @return Client that resolves the current stored secret for each request.
     */
    public static OceanBaseClient fromProject(LoadedProject project, String connectionName) {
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
    public static OceanBaseClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static OceanBaseClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "oceanbase".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "OceanBase connection is missing"));
        if (!"oceanbase".equals(selected.getProvider()))
            throw new IllegalArgumentException("OceanBase connection provider differs");
        long timeout = 10000000000L;
        long limit = 1048576;
        String baseUrl = "https://api-cloud-cn.oceanbase.com";
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "site":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("invalid OceanBase site");
                    switch (value.textValue()) {
                        case "":
                        case "domestic":
                            break;
                        case "international":
                            baseUrl = "https://api-cloud.oceanbase.com";
                            break;
                        default:
                            throw new IllegalArgumentException("invalid OceanBase site");
                    }
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid OceanBase timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid OceanBase response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown OceanBase configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("oceanbase", connectionName),
                        material -> {
                            if (material.size() != 3
                                    || !material.path("access_key_id").isTextual()
                                    || !material.path("access_key_secret").isTextual()
                                    || !material.path("project_id").isTextual())
                                throw new IllegalArgumentException("invalid credential fields");
                            return new Credentials(
                                    new SecretString(material.get("access_key_id").textValue()),
                                    new SecretString(material.get("access_key_secret").textValue()),
                                    new SecretString(material.get("project_id").textValue()));
                        },
                        null);
        return new OceanBaseClient(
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
     * List one page of instances in the selected OceanBase Cloud project.
     *
     * @return Query that completes at most one Digest challenge per invocation.
     */
    public Query<ListInstancesInput, ListInstancesOutput> listInstances() {
        return new ListInstancesOperation(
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
            throw new IllegalStateException("Invalid OceanBase operation definition", error);
        }
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                OceanBaseClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/oceanbase/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid OceanBase resource", e);
        }
    }
}
