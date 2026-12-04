// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kf5;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for KF5 read-only queries. */
public final class KF5Client {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<KF5Credentials> credentials;
    private final ProviderHttpTransport transport;
    private final long byteLimit;

    /**
     * Bind a call-time credential source and transport. Responses are limited to 1–16777216 bytes.
     */
    public KF5Client(
            CredentialProvider<KF5Credentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0 || maxResponseBytes > (16L << 20))
            throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static KF5Client fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /** Bind a project connection with an injected transport for network testing. */
    public static KF5Client fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static KF5Client bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "kf5".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("KF5 connection is missing"));
        if (!"kf5".equals(selected.getProvider()))
            throw new IllegalArgumentException("KF5 connection provider differs");
        long timeout = 10000000000L;
        long limit = 262144;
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
                        throw new IllegalArgumentException("Invalid KF5 timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid KF5 response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown KF5 configuration field");
            }
        }
        ProjectCredentialProvider<KF5Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("kf5", connectionName),
                        material -> {
                            if (material.size() != 3
                                    || !material.path("subdomain").isTextual()
                                    || !material.path("email").isTextual()
                                    || !material.path("apiToken").isTextual())
                                throw new IllegalArgumentException("invalid credential fields");
                            return new KF5Credentials(
                                    material.get("subdomain").textValue(),
                                    new SecretString(material.get("email").textValue()),
                                    new SecretString(material.get("apiToken").textValue()));
                        },
                        null);
        return new KF5Client(
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS)
                        : transport,
                limit);
    }

    /** Bind the read-only ticket query. */
    public Query<GetTicketInput, GetTicketOutput> getTicket() {
        return new GetTicketQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid KF5 operation definition", error);
        }
    }

    KF5Credentials resolveCredentials(Call call) throws IOException, InterruptedException {
        KF5Credentials resolved;
        try {
            resolved = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (resolved == null
                || !resolved.subdomain.matches("[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")
                || !resolved.email.reveal().matches("[!-?A-~]*@[!-?A-~]*")
                || resolved.email.reveal().length() > 254
                || !resolved.apiToken.reveal().matches("[!-~]{1,1024}"))
            throw new CredentialFailure();
        return resolved;
    }

    ProviderHttpResponse send(KF5Credentials credentials, long id)
            throws IOException, InterruptedException {
        String url = "https://" + credentials.subdomain + ".kf5.com/apiv2/tickets/" + id + ".json";
        String account = credentials.email.reveal() + "/token:" + credentials.apiToken.reveal();
        String authorization =
                "Basic "
                        + Base64.getEncoder()
                                .encodeToString(
                                        account.getBytes(
                                                java.nio.charset.StandardCharsets.US_ASCII));
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", url)
                        .header("Accept", "application/json")
                        .header("Authorization", authorization)
                        .build());
    }

    static final class CredentialFailure extends IOException {
        CredentialFailure() {
            super("KF5 tenant credentials are unavailable or invalid");
        }
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                KF5Client.class.getResourceAsStream("/META-INF/dex-connectors/kf5/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid KF5 resource", e);
        }
    }
}
