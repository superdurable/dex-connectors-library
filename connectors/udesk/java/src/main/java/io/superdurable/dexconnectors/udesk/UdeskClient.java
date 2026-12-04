// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.udesk;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Udesk read-only queries. */
public final class UdeskClient {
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
        final SecretString adminEmail;
        final SecretString apiToken;

        /** Bind the two credential values resolved for the current call. */
        public Credentials(SecretString adminEmail, SecretString apiToken) {
            this.adminEmail = Objects.requireNonNull(adminEmail);
            this.apiToken = Objects.requireNonNull(apiToken);
        }
    }

    /**
     * Bind the account origin, per-call credentials, transport and positive response limit in
     * bytes.
     */
    public UdeskClient(
            String origin,
            CredentialProvider<Credentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.origin = accountOrigin(origin);
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static UdeskClient fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /** Bind a project connection with an injected transport for network testing. */
    public static UdeskClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static UdeskClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "udesk".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Udesk connection is missing"));
        if (!"udesk".equals(selected.getProvider()))
            throw new IllegalArgumentException("Udesk connection provider differs");
        long timeout = 10000000000L;
        String origin = "";
        long limit = 262144;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Udesk API origin");
                    origin = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Udesk timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Udesk response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Udesk configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("udesk", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("admin_email").isTextual()
                                    || !material.path("api_token").isTextual())
                                throw new IllegalArgumentException("invalid credential fields");
                            return new Credentials(
                                    new SecretString(material.get("admin_email").textValue()),
                                    new SecretString(material.get("api_token").textValue()));
                        },
                        null);
        String account = accountOrigin(origin);
        return new UdeskClient(
                account,
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout),
                                isLoopback(account)
                                        ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                        : AddressPolicy.PUBLIC_HTTPS)
                        : transport,
                limit);
    }

    /** Bind the read-only ticket status list query. */
    public Query<ListTicketStatusesInput, ListTicketStatusesOutput> listTicketStatuses() {
        return new ListTicketStatusesQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Udesk operation definition", error);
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

    private static String accountOrigin(String raw) {
        String origin = ProviderHttp.validateBaseUrl(raw).toLowerCase(Locale.ROOT);
        if (isLoopback(origin)
                || origin.matches("https://[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\\.udesk\\.cn"))
            return origin;
        throw new IllegalArgumentException(
                "Udesk requires an HTTPS account subdomain or loopback origin");
    }

    private static boolean isLoopback(String origin) {
        return origin.matches("https?://(?:localhost|127\\.0\\.0\\.1|\\[::1\\])(?::[0-9]+)?");
    }

    static boolean validEmail(String email) {
        if (email.isEmpty()
                || email.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 320
                || whitespace(email.codePointAt(0))
                || whitespace(email.codePointBefore(email.length()))) return false;
        int at = email.indexOf('@');
        return at > 0
                && at == email.lastIndexOf('@')
                && email.indexOf('.', at + 1) >= 0
                && email.chars().noneMatch(c -> " \t\r\n&=?#".indexOf(c) >= 0);
    }

    private static boolean whitespace(int c) {
        return c == 0x85 || Character.isSpaceChar(c) || c >= 9 && c <= 13;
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
                UdeskClient.class.getResourceAsStream("/META-INF/dex-connectors/udesk/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Udesk resource", e);
        }
    }
}
