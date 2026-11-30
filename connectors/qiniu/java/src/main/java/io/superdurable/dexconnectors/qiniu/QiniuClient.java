// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qiniu;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.net.URI;
import java.time.*;
import java.util.*;

/** Shared binding for Qiniu read-only queries. */
public final class QiniuClient {
    static final ObjectMapper JSON = new ObjectMapper();

    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<Credentials> credentials;
    private final ProviderHttpTransport transport;
    final URI bucketsUrl;
    private final long byteLimit;

    /** The paired access key and secret key required by the provider. */
    public static final class Credentials {
        final SecretString accessKey;
        final SecretString secretKey;

        /** Bind the two credential values resolved for the current call. */
        public Credentials(SecretString accessKey, SecretString secretKey) {
            this.accessKey = Objects.requireNonNull(accessKey);
            this.secretKey = Objects.requireNonNull(secretKey);
        }
    }

    /** Bind a call-time credential source and transport. The response bound is in bytes. */
    public QiniuClient(
            CredentialProvider<Credentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes,
            String baseUrl) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes < 0) throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes == 0 ? 262144 : maxResponseBytes;
        bucketsUrl =
                URI.create(
                        ProviderHttp.validateBaseUrl(
                                        baseUrl.isEmpty() ? "https://uc.qiniuapi.com" : baseUrl)
                                + "/buckets");
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static QiniuClient fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /** Bind a project connection with an injected transport for network testing. */
    public static QiniuClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static QiniuClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "qiniu".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Qiniu connection is missing"));
        if (!"qiniu".equals(selected.getProvider()))
            throw new IllegalArgumentException("Qiniu connection provider differs");
        long timeout = 10000000000L;
        long limit = 262144;
        String baseUrl = "";
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Qiniu endpoint");
                    baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Qiniu timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Qiniu response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Qiniu configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("qiniu", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("access_key").isTextual()
                                    || !material.path("secret_key").isTextual())
                                throw new IllegalArgumentException("invalid credential fields");
                            return new Credentials(
                                    new SecretString(material.get("access_key").textValue()),
                                    new SecretString(material.get("secret_key").textValue()));
                        },
                        null);
        return new QiniuClient(
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout),
                                baseUrl.regionMatches(true, 0, "http://", 0, 7)
                                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                        : AddressPolicy.PUBLIC_HTTPS)
                        : transport,
                limit,
                baseUrl);
    }

    /** Bind the read-only bucket list query. */
    public Query<ListBucketsInput, ListBucketsOutput> listBuckets() {
        return new ListBucketsQuery(this, Clock.systemUTC());
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Qiniu operation definition", error);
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
                QiniuClient.class.getResourceAsStream("/META-INF/dex-connectors/qiniu/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Qiniu resource", e);
        }
    }
}
