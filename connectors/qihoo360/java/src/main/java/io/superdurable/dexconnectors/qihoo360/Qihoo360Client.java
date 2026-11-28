// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qihoo360;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Model settings and call-time credentials for Qihoo360 text generation. */
public final class Qihoo360Client {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String DEFAULT_MODEL = "360zhinao/360zhinao-pro";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String model;
    private final int byteLimit;

    /** Bind the default model and resolve credentials for each generation attempt. */
    public Qihoo360Client(CredentialProvider<SecretString> credentials) {
        this(DEFAULT_MODEL, credentials);
    }

    /** Bind a model identifier with a 120-second timeout and two MiB response limit. */
    public Qihoo360Client(String model, CredentialProvider<SecretString> credentials) {
        this(
                credentials,
                model,
                new ProviderHttpClient(Duration.ofSeconds(120), AddressPolicy.PUBLIC_HTTPS),
                2097152);
    }

    /** Bind a provider model, a caller-owned transport, and a positive response limit in bytes. */
    public Qihoo360Client(
            CredentialProvider<SecretString> credentials,
            String model,
            ProviderHttpTransport transport,
            int maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.model = model.isEmpty() ? DEFAULT_MODEL : model;
        if (!this.model.matches("[a-zA-Z0-9_./-]{1,128}"))
            throw new IllegalArgumentException("Invalid model identifier");
        if (maxResponseBytes <= 0 || maxResponseBytes > (16 << 20))
            throw new IllegalArgumentException("Invalid Qihoo360 model settings or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static Qihoo360Client fromProject(LoadedProject project, String connectionName) {
        return fromProject(project, connectionName, null);
    }

    /**
     * Load project settings and use the supplied transport when present. Null selects provider
     * HTTPS.
     */
    public static Qihoo360Client fromProject(
            LoadedProject project, String connectionName, ProviderHttpTransport transport) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(entry ->
                                "qihoo360".equals(entry.getConnectorId())
                                        && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(() ->
                                new IllegalArgumentException("Qihoo360 connection is missing"));
        if (!"qihoo360".equals(selected.getProvider()))
            throw new IllegalArgumentException("Qihoo360 connection provider differs");
        long timeout = 120000000000L;
        String model = DEFAULT_MODEL;
        int limit = 2097152;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "model":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Qihoo360 model setting");
                    if (!value.textValue().isEmpty()) model = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Qihoo360 timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToInt())
                        throw new IllegalArgumentException("Invalid Qihoo360 response limit");
                    if (value.intValue() != 0) limit = value.intValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Qihoo360 configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("qihoo360", connectionName),
                        material -> {
                            if (material.size() != 1 || !material.path("api_key").isTextual())
                                throw new IllegalArgumentException("Invalid credential fields");
                            return new SecretString(material.get("api_key").textValue());
                        },
                        null);
        return new Qihoo360Client(
                provider,
                model,
                transport != null
                        ? transport
                        : new ProviderHttpClient(
                                Duration.ofNanos(timeout), AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Generate a bounded text response from Qihoo360. */
    public Query<GenerateTextInput, GenerateTextOutput> generateText() {
        return new TextGenerationQuery(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Qihoo360 operation definition", error);
        }
    }

    ProviderHttpResponse send(Call call, GenerateTextInput input)
            throws IOException, InterruptedException {
        SecretString credential;
        try {
            credential = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw new CredentialFailure();
        }
        if (credential == null || !credential.reveal().matches("[!-~]{1,512}"))
            throw new CredentialFailure();
        com.fasterxml.jackson.databind.node.ObjectNode payload =
                JSON.createObjectNode().put("model", model);
        payload.putArray("messages").addObject().put("role", "user").put("content", input.prompt);
        payload.put("stream", false)
                .put("max_tokens", input.maxOutputTokens == 0 ? 1024 : input.maxOutputTokens);

        return transport.send(
                ProviderHttpRequest.newBuilder("POST", "https://api.360.cn/v1/chat/completions")
                        .header("Accept", "application/json")
                        .header("Content-Type", "application/json")
                        .header("Authorization", "Bearer " + credential.reveal())
                        .body(JSON.writeValueAsBytes(payload))
                        .build());
    }

    static final class CredentialFailure extends IOException {}

    int byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                Qihoo360Client.class.getResourceAsStream(
                        "/META-INF/dex-connectors/qihoo360/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Qihoo360 resource", e);
        }
    }
}
