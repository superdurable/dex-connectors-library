// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.volcengine;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Volcengine read-only queries. */
public final class VolcengineClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String DEFAULT_BASE_URL = "https://ecs.cn-beijing.volcengineapi.com";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<Credentials> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final int byteLimit;
    final String region;
    final String service;

    /** Bind the default provider endpoint and resolve credentials for each read. */
    public VolcengineClient(CredentialProvider<Credentials> credentials) {
        this(DEFAULT_BASE_URL, credentials);
    }

    VolcengineClient(String baseUrl, CredentialProvider<Credentials> credentials) {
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

    VolcengineClient(
            CredentialProvider<Credentials> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this(credentials, baseUrl, transport, maxResponseBytes, "cn-beijing", "ecs");
    }

    VolcengineClient(
            CredentialProvider<Credentials> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            int maxResponseBytes,
            String region,
            String service) {
        if (!region.matches("[a-z0-9_-]{1,64}") || !service.matches("[a-z0-9_-]{1,64}"))
            throw new IllegalArgumentException("Invalid Volcengine signing scope");
        this.region = region;
        this.service = service;
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl.isEmpty() ? DEFAULT_BASE_URL : baseUrl);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Volcengine endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static VolcengineClient fromProject(LoadedProject project, String connectionName) {
        String baseUrl = DEFAULT_BASE_URL;
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "volcengine".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Volcengine connection is missing"));
        if (!"volcengine".equals(selected.getProvider()))
            throw new IllegalArgumentException("Volcengine connection provider differs");
        String region = "cn-beijing", service = "ecs";
        long timeout = 10000000000L;
        int limit = 262144;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Volcengine API base URL");
                    if (!value.textValue().isEmpty())
                        baseUrl = ProviderHttp.validateBaseUrl(value.textValue());
                    break;
                case "region":
                case "service":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Volcengine signing scope");
                    if (!value.textValue().isEmpty()) {
                        if (field.getKey().equals("region")) region = value.textValue();
                        else service = value.textValue();
                    }
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Volcengine timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Volcengine response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Volcengine configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("volcengine", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("access_key_id").isTextual()
                                    || !material.path("secret_access_key").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new Credentials(
                                    new SecretString(material.get("access_key_id").textValue()),
                                    new SecretString(
                                            material.get("secret_access_key").textValue()));
                        },
                        null);
        return new VolcengineClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit,
                region,
                service);
    }

    /** List the ECS regions returned by Volcengine. */
    public Query<DescribeRegionsInput, DescribeRegionsOutput> describeRegions() {
        return new DescribeRegionsQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Volcengine operation definition", error);
        }
    }

    Credentials resolveCredentials(Call call) throws IOException, InterruptedException {
        return credentials.resolve(call);
    }

    String signingHost() {
        return java.net.URI.create(baseUrl).getRawAuthority();
    }

    ProviderHttpResponse getRegions(String path, Map<String, String> headers)
            throws IOException, InterruptedException {
        ProviderHttpRequest.Builder request =
                ProviderHttpRequest.newBuilder("GET", baseUrl + path)
                        .header("Accept", "application/json");
        headers.forEach(request::header);
        return transport.send(request.build());
    }

    int byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                VolcengineClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/volcengine/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Volcengine resource", e);
        }
    }
}
