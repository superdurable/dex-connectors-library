// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.taosdata;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Resolve TDengine Cloud instance credentials for each database query. */
public final class TDengineClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<Credentials> credentials;
    private final ProviderHttpTransport transport;

    private final int byteLimit;

    /** Bind the public Cloud API with a ten-second timeout and a 1 MiB response limit. */
    public TDengineClient(CredentialProvider<Credentials> credentials) {
        this(
                credentials,
                new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
                1 << 20);
    }

    /** Use a caller-owned transport and a byte limit from one byte through 16 MiB. */
    public TDengineClient(
            CredentialProvider<Credentials> credentials,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);

        if (maxResponseBytes <= 0 || maxResponseBytes > 16 << 20)
            throw new IllegalArgumentException(
                    "TDengine response limit must be from one byte through 16 MiB");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static TDengineClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "taosdata".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("TDengine connection is missing"));
        if (!"taosdata".equals(selected.getProvider()))
            throw new IllegalArgumentException("TDengine connection provider differs");
        long timeout = 10000000000L;
        int limit = 1048576;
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
                        throw new IllegalArgumentException("Invalid TDengine timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid TDengine response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown TDengine configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("taosdata", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("cloud_url").isTextual()
                                    || !material.path("cloud_token").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new Credentials(
                                    new SecretString(material.get("cloud_url").textValue()),
                                    new SecretString(material.get("cloud_token").textValue()));
                        },
                        null);
        return new TDengineClient(
                provider,
                new ProviderHttpClient(Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Read the bounded TDengine databases page. */
    public Query<ListDatabasesInput, ListDatabasesOutput> listDatabases() {
        return new ListDatabasesOperation(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid TDengine operation definition", error);
        }
    }

    Credentials resolve(Call call) throws IOException, InterruptedException {
        return credentials.resolve(call);
    }

    ProviderHttpResponse send(ProviderHttpRequest request)
            throws IOException, InterruptedException {
        return transport.send(request);
    }

    int byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                TDengineClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/taosdata/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid TDengine resource", e);
        }
    }
}
