// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.submail;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for Submail read-only queries. */
public final class SubmailClient {
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SubmailCredentials> credentials;
    private final ProviderHttpTransport transport;
    private static final String DEFAULT_BASE_URL = "https://api-v4.mysubmail.com";
    private final String baseUrl;
    private final long byteLimit;

    /** Bind a call-time credential source and transport. The response size limit is in bytes. */
    public SubmailClient(
            String baseUrl,
            CredentialProvider<SubmailCredentials> credentials,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl);
        if (!java.net.URI.create(this.baseUrl).getRawPath().isEmpty())
            throw new IllegalArgumentException("SUBMAIL API URL must be a host root");
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("invalid response size limit");
        byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static SubmailClient fromProject(LoadedProject project, String connectionName) {
        return bindProject(project, connectionName, null);
    }

    /** Bind a project connection with an injected transport for network testing. */
    public static SubmailClient fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        return bindProject(project, connectionName, Objects.requireNonNull(transport));
    }

    private static SubmailClient bindProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "submail".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Submail connection is missing"));
        if (!"submail".equals(selected.getProvider()))
            throw new IllegalArgumentException("Submail connection provider differs");
        String baseUrl = DEFAULT_BASE_URL;
        long timeout = 15000000000L;
        long limit = 4096;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("invalid Submail base URL");
                    if (!value.asText().isEmpty()) baseUrl = value.asText();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Submail timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Submail response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Submail configuration field");
            }
        }
        ProjectCredentialProvider<SubmailCredentials> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("submail", connectionName),
                        material -> {
                            if (material.size() != 2
                                    || !material.path("appId").isTextual()
                                    || !material.path("appKey").isTextual())
                                throw new IllegalArgumentException(
                                        "invalid Submail credential fields");
                            return new SubmailCredentials(
                                    material.get("appId").asText(),
                                    new SecretString(material.get("appKey").asText()));
                        },
                        null);
        return new SubmailClient(
                baseUrl,
                provider,
                transport == null
                        ? new ProviderHttpClient(
                                Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS)
                        : transport,
                limit);
    }

    /** Bind the read-only SMS balance query. */
    public Query<GetSMSBalanceInput, SMSBalance> getSMSBalance() {
        return new GetSMSBalanceQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Submail operation definition", error);
        }
    }

    SubmailCredentials resolveCredentials(Call call) throws IOException, InterruptedException {
        SubmailCredentials resolved;
        try {
            resolved = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (resolved == null
                || !resolved.appId.matches("[!-~]{1,128}")
                || resolved.appKey.reveal().isEmpty()
                || resolved.appKey.reveal().contains("\r")
                || resolved.appKey.reveal().contains("\n")) throw new CredentialFailure();
        return resolved;
    }

    ProviderHttpResponse send(SubmailCredentials credentials)
            throws IOException, InterruptedException {
        Map<String, List<String>> form = new TreeMap<>();
        form.put("appid", Collections.singletonList(credentials.appId));
        form.put("signature", Collections.singletonList(credentials.appKey.reveal()));
        return transport.send(
                ProviderHttpRequest.newBuilder("POST", baseUrl + "/balance/sms.json")
                        .header("Accept", "application/json")
                        .header("Content-Type", "application/x-www-form-urlencoded")
                        .body(
                                ProviderHttp.encodeQueryValues(form)
                                        .getBytes(java.nio.charset.StandardCharsets.UTF_8))
                        .build());
    }

    static final class CredentialFailure extends IOException {
        CredentialFailure() {
            super("Submail credentials are unavailable or invalid");
        }
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                SubmailClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/submail/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Submail resource", e);
        }
    }
}
