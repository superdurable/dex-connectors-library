// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaidi100;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Kuaidi100 waybill trace queries. */
public final class Kuaidi100Client {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String BASE_URL = "https://poll.kuaidi100.com";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<Credentials> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final int byteLimit;

    /** Use the public API, a ten-second request timeout, and a 1 MiB response limit. */
    public Kuaidi100Client(CredentialProvider<Credentials> credentials) {
        this(
                credentials,
                BASE_URL,
                new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PUBLIC_HTTPS),
                1048576);
    }

    /**
     * Bind a configured API root, a caller-owned transport, and a positive response limit in bytes.
     */
    public Kuaidi100Client(
            CredentialProvider<Credentials> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Kuaidi100 endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static Kuaidi100Client fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "kuaidi100".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Kuaidi100 connection is missing"));
        if (!"kuaidi100".equals(selected.getProvider()))
            throw new IllegalArgumentException("Kuaidi100 connection provider differs");
        long timeout = 10000000000L;
        String baseUrl = BASE_URL;
        int limit = 1048576;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Kuaidi100 base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Kuaidi100 timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Kuaidi100 response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Kuaidi100 configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("kuaidi100", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("customer").isTextual()
                                    || !material.path("key").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new Credentials(
                                    new SecretString(material.get("customer").textValue()),
                                    new SecretString(material.get("key").textValue()));
                        },
                        null);
        return new Kuaidi100Client(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Bind a read-only query for this provider's authorized waybills. */
    public Query<QueryTrackingInput, QueryTrackingOutput> queryTracking() {
        return new TraceQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Kuaidi100 operation definition", error);
        }
    }

    Credentials account(Call call) throws CredentialFailure, InterruptedException {
        Credentials account;
        try {
            account = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (account == null || !validCredential(account.customer) || !validCredential(account.key))
            throw new CredentialFailure();
        return account;
    }

    ProviderHttpResponse send(Credentials account, QueryTrackingInput input)
            throws IOException, InterruptedException {
        return transport.send(SignedRequest.build(baseUrl, account, input));
    }

    private static boolean validCredential(SecretString secret) {
        if (secret == null) return false;
        String value = secret.reveal();
        return !value.isEmpty()
                && value.getBytes(java.nio.charset.StandardCharsets.UTF_8).length <= 512
                && !value.matches("(?s)^[\\p{IsWhite_Space}].*|.*[\\p{IsWhite_Space}]$")
                && !value.matches("(?s).*[ \\t\\r\\n].*");
    }

    static final class CredentialFailure extends IOException {}

    int byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                Kuaidi100Client.class.getResourceAsStream(
                        "/META-INF/dex-connectors/kuaidi100/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Kuaidi100 resource", e);
        }
    }
}
