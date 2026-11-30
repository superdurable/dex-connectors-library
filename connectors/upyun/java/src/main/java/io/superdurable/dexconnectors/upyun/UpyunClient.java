// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.upyun;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.net.URI;
import java.time.*;
import java.util.*;

/** Shared binding for Upyun read-only queries. */
public final class UpyunClient {
    static final ObjectMapper JSON = new ObjectMapper();

    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<Credentials> credentials;
    private final ProviderHttpTransport transport;
    final URI usageUrl;
    private final long byteLimit;

    /** The operator name and secret password required by the provider. */
    public static final class Credentials {
        final String operator;
        final SecretString password;

        /** Bind the two credential values resolved for the current call. */
        public Credentials(String operator, SecretString password) {
            this.operator = Objects.requireNonNull(operator);
            this.password = Objects.requireNonNull(password);
        }
    }

    /** Bind a call-time credential source and transport. The response bound is in bytes. */
    public UpyunClient(
            CredentialProvider<Credentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes,
            String baseUrl,
            String bucket) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes < 0) throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes == 0 ? 1024 : maxResponseBytes;
        if (bucket == null || !bucket.matches("[a-z][a-z0-9-]{4,19}"))
            throw new IllegalArgumentException("Invalid UPYUN bucket");
        usageUrl =
                URI.create(
                        ProviderHttp.validateBaseUrl(
                                        baseUrl.isEmpty() ? "https://v0.api.upyun.com" : baseUrl)
                                + "/"
                                + bucket
                                + "/?usage");
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static UpyunClient fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /** Bind a project connection with an injected transport for network testing. */
    public static UpyunClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static UpyunClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "upyun".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Upyun connection is missing"));
        if (!"upyun".equals(selected.getProvider()))
            throw new IllegalArgumentException("Upyun connection provider differs");
        long timeout = 15000000000L;
        long limit = 1024;
        String baseUrl = "", bucket = "";
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid UPYUN endpoint");
                    baseUrl = value.textValue();
                    break;
                case "bucket":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid UPYUN bucket");
                    bucket = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Upyun timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Upyun response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Upyun configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("upyun", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("operator").isTextual()
                                    || !material.path("password").isTextual())
                                throw new IllegalArgumentException("invalid credential fields");
                            return new Credentials(
                                    material.get("operator").textValue(),
                                    new SecretString(material.get("password").textValue()));
                        },
                        null);
        return new UpyunClient(
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS)
                        : transport,
                limit,
                baseUrl,
                bucket);
    }

    /** Bind the read-only storage usage query. */
    public Query<GetServiceUsageInput, GetServiceUsageOutput> getServiceUsage() {
        return new GetServiceUsageQuery(this, Clock.systemUTC());
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Upyun operation definition", error);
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

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                UpyunClient.class.getResourceAsStream("/META-INF/dex-connectors/upyun/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Upyun resource", e);
        }
    }
}
