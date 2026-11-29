// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.baishancloud;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for BaishanCloud read-only queries. */
public final class BaishanCloudClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    static final String DEFAULT_BASE_URL = "https://cdn.api.baishan.com";
    private final String baseUrl;
    private final long byteLimit;

    /** Bind a call-time credential source and transport. The response limit is in bytes. */
    public BaishanCloudClient(
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            String baseUrl,
            long maxResponseBytes) {
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl);
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static BaishanCloudClient fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /** Bind a project connection with an injected transport for network testing. */
    public static BaishanCloudClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static BaishanCloudClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "baishancloud".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("BaishanCloud connection is missing"));
        if (!"baishancloud".equals(selected.getProvider()))
            throw new IllegalArgumentException("BaishanCloud connection provider differs");
        String baseUrl = DEFAULT_BASE_URL;
        long timeout = 15000000000L;
        long limit = 1048576;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid BaishanCloud base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid BaishanCloud timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid BaishanCloud response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown BaishanCloud configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("baishancloud", connectionName),
                        material -> {
                            if (material.size() != 1 || !material.path("token").isTextual())
                                throw new IllegalArgumentException("invalid credential fields");
                            return new SecretString(material.get("token").textValue());
                        },
                        null);
        return new BaishanCloudClient(
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout), AddressPolicy.PRIVATE_NETWORK_HTTP)
                        : transport,
                baseUrl,
                limit);
    }

    /** Bind the read-only domain detail query. */
    public Query<DescribeDomainInput, DomainDetail> describeDomain() {
        return new DescribeDomainQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid BaishanCloud operation definition", error);
        }
    }

    SecretString resolveCredentials(Call call) throws IOException, InterruptedException {
        SecretString resolved;
        try {
            resolved = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (resolved == null || !resolved.reveal().matches("[!-~]{1,512}"))
            throw new CredentialFailure();
        return resolved;
    }

    ProviderHttpResponse send(SecretString credentials, String domain)
            throws IOException, InterruptedException {
        Map<String, List<String>> query = new TreeMap<>();
        query.put("domains", Collections.singletonList(domain));
        query.put("token", Collections.singletonList(credentials.reveal()));
        return transport.send(
                ProviderHttpRequest.newBuilder(
                                "GET",
                                baseUrl + "/v2/domain?" + ProviderHttp.encodeQueryValues(query))
                        .header("Accept", "application/json")
                        .build());
    }

    static final class CredentialFailure extends IOException {
        CredentialFailure() {
            super("BaishanCloud token is unavailable or invalid");
        }
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                BaishanCloudClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/baishancloud/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid BaishanCloud resource", e);
        }
    }
}
