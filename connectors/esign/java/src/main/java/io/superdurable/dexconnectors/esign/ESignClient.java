// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.esign;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for ESign read-only queries. */
public final class ESignClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<Credentials> credentials;
    private final ProviderHttpTransport transport;
    private final long byteLimit;

    /** Application ID and signing secret resolved together for each provider call. */
    public static final class Credentials {
        private final String appId;
        private final SecretString appSecret;

        /** Bind the application's ID and secret without contacting eSign. */
        public Credentials(String appId, SecretString appSecret) {
            this.appId = Objects.requireNonNull(appId);
            this.appSecret = Objects.requireNonNull(appSecret);
        }
    }

    /**
     * Bind a call-time credential source and transport. Responses are limited to 1–16777216 bytes.
     */
    public ESignClient(
            CredentialProvider<Credentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0 || maxResponseBytes > (16L << 20))
            throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static ESignClient fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /** Bind a project connection with an injected transport for network testing. */
    public static ESignClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static ESignClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "esign".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("ESign connection is missing"));
        if (!"esign".equals(selected.getProvider()))
            throw new IllegalArgumentException("ESign connection provider differs");
        long timeout = 10000000000L;
        long limit = 1048576;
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
                        throw new IllegalArgumentException("Invalid ESign timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid ESign response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown ESign configuration field");
            }
        }
        ProjectCredentialProvider<Credentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("esign", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("app_id").isTextual()
                                    || !material.path("app_secret").isTextual())
                                throw new IllegalArgumentException("invalid credential fields");
                            return new Credentials(
                                    material.get("app_id").textValue(),
                                    new SecretString(material.get("app_secret").textValue()));
                        },
                        null);
        return new ESignClient(
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS)
                        : transport,
                limit);
    }

    /** Bind the read-only signing status query. */
    public Query<GetSignFlowStatusInput, GetSignFlowStatusOutput> getSignFlowStatus() {
        return new GetSignFlowStatusQuery(this, Clock.systemUTC());
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid ESign operation definition", error);
        }
    }

    Credentials resolveCredentials(Call call) throws IOException, InterruptedException {
        Credentials resolved;
        try {
            resolved = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (resolved == null
                || !resolved.appId.matches("[!-~]{1,1024}")
                || !resolved.appSecret.reveal().matches("[!-~]{1,1024}"))
            throw new CredentialFailure();
        return resolved;
    }

    ProviderHttpResponse send(Credentials credentials, String flowId, long timestamp)
            throws IOException, InterruptedException {
        String path = "/v3/sign-flow/" + flowId + "/detail";
        String contentType = "application/json; charset=UTF-8";
        String canonical = "GET\n*/*\n\n" + contentType + "\n\n" + path;
        String signature;
        try {
            javax.crypto.Mac mac = javax.crypto.Mac.getInstance("HmacSHA256");
            mac.init(
                    new javax.crypto.spec.SecretKeySpec(
                            credentials
                                    .appSecret
                                    .reveal()
                                    .getBytes(java.nio.charset.StandardCharsets.UTF_8),
                            "HmacSHA256"));
            signature =
                    Base64.getEncoder()
                            .encodeToString(
                                    mac.doFinal(
                                            canonical.getBytes(
                                                    java.nio.charset.StandardCharsets.UTF_8)));
        } catch (java.security.GeneralSecurityException unavailable) {
            throw new IllegalStateException("HMAC-SHA256 is unavailable", unavailable);
        }
        return transport.send(
                ProviderHttpRequest.newBuilder("GET", "https://openapi.esign.cn" + path)
                        .header("Accept", "*/*")
                        .header("Content-Type", contentType)
                        .header("X-Tsign-Open-App-Id", credentials.appId)
                        .header("X-Tsign-Open-Auth-Mode", "Signature")
                        .header("X-Tsign-Open-Ca-Timestamp", Long.toString(timestamp))
                        .header("X-Tsign-Open-Ca-Signature", signature)
                        .build());
    }

    static final class CredentialFailure extends IOException {
        CredentialFailure() {
            super("eSign app credentials are unavailable or invalid");
        }
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                ESignClient.class.getResourceAsStream("/META-INF/dex-connectors/esign/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid ESign resource", e);
        }
    }
}
