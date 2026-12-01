// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;

import java.io.*;
import java.time.*;
import java.util.*;

/** Shared binding for WhatsApp messaging operations. */
public final class WhatsAppClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final long byteLimit;

    /**
     * Bind a configured API root, a caller-owned transport, and a positive response limit in bytes.
     */
    public WhatsAppClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl).replaceAll("/+$", "");
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid WhatsApp endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static WhatsAppClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "whatsapp-business".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "WhatsApp connection is missing"));
        if (!"whatsapp-business".equals(selected.getProvider()))
            throw new IllegalArgumentException("WhatsApp connection provider differs");
        long timeout = 15000000000L;
        String baseUrl = "https://graph.facebook.com/v25.0";
        long limit = 1048576;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid WhatsApp base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid WhatsApp timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid WhatsApp response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown WhatsApp configuration field");
            }
        }
        ConnectionKey key = new ConnectionKey("whatsapp-business", connectionName);
        CredentialProvider<SecretString> provider =
                call -> {
                    if (!connectionName.equals(call.getConnection().getName())
                            || !"whatsapp-business".equals(call.getOperation().getConnectorId()))
                        throw new IllegalArgumentException(
                                "WhatsApp call differs from project connection");
                    JsonNode material = project.resolveCredential(key, call.getId().value());
                    if (material.size() != 1 || !material.path("access_token").isTextual())
                        throw new IllegalArgumentException("Invalid WhatsApp access token");
                    return new SecretString(material.get("access_token").textValue());
                };
        return new WhatsAppClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout), AddressPolicy.PRIVATE_NETWORK_HTTP),
                limit);
    }

    /** Bind the business phone-number Query to this connection. */
    public Query<ListPhoneNumbersInput, PhoneNumbersPage> listPhoneNumbers() {
        return new ListPhoneNumbersOperation(this);
    }

    ProviderHttpRequest request(ListPhoneNumbersInput input, String token) {
        String url = baseUrl + "/" + input.businessAccountId + "/phone_numbers";
        if (!input.after.isEmpty()) url += "?after=" + queryValue(input.after);
        return ProviderHttpRequest.newBuilder("GET", url)
                .header("Accept", "application/json")
                .header("Authorization", "Bearer " + token)
                .header("User-Agent", "Dex Connector (https://superdurable.io)")
                .build();
    }

    /** Send plain text within a customer service window. */
    public Mutation<SendTextMessageInput, SentMessage> sendTextMessage() {
        return new SendMessageOperation<>(this, "sendTextMessage");
    }

    /** Send an approved message template with optional substitutions. */
    public Mutation<SendTemplateMessageInput, SentMessage> sendTemplateMessage() {
        return new SendMessageOperation<>(this, "sendTemplateMessage");
    }

    ProviderHttpRequest messageRequest(String sender, String token, byte[] body) {
        return ProviderHttpRequest.newBuilder("POST", baseUrl + "/" + sender + "/messages")
                .header("Accept", "application/json")
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + token)
                .body(body)
                .build();
    }

    private static String queryValue(String value) {
        try {
            return java.net.URLEncoder.encode(value, "UTF-8")
                    .replace("*", "%2A")
                    .replace("%7E", "~");
        } catch (UnsupportedEncodingException impossible) {
            throw new AssertionError(impossible);
        }
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid WhatsApp operation definition", error);
        }
    }

    SecretString resolve(Call call) throws IOException, InterruptedException {
        return credentials.resolve(call);
    }

    ProviderHttpResponse send(ProviderHttpRequest request)
            throws IOException, InterruptedException {
        return transport.send(request);
    }

    static Duration retryDelay(ProviderHttpResponse response) {
        return ProviderHttp.parseRetryAfter(
                response.getHeaders().first("Retry-After"), Instant.now());
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                WhatsAppClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/meta/whatsapp-business/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid WhatsApp resource", e);
        }
    }
}
