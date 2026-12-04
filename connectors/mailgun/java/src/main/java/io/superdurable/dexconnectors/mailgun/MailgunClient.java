// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

/** Shared binding for Mailgun domain reads, event reads and bounded message sends. */
public final class MailgunClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String BASE_URL = "https://api.mailgun.net";
    private static final JsonNode DEFINITIONS = readResource("operation-definitions.json");
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    private final String baseUrl;
    private final long byteLimit;

    /** Use the public API, a 15-second request timeout, and a 1 MiB response limit. */
    public MailgunClient(CredentialProvider<SecretString> credentials) {
        this(
                credentials,
                BASE_URL,
                new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.PUBLIC_HTTPS),
                1 << 20);
    }

    /**
     * Bind a configured API root, a caller-owned transport, and a positive response limit in bytes.
     */
    public MailgunClient(
            CredentialProvider<SecretString> credentials,
            String baseUrl,
            ProviderHttpTransport transport,
            long maxResponseBytes) {
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.baseUrl = ProviderHttp.validateBaseUrl(baseUrl).replaceAll("/+$", "");
        if (maxResponseBytes <= 0)
            throw new IllegalArgumentException("Invalid Mailgun endpoint or response size");
        this.byteLimit = maxResponseBytes;
    }

    /** Load the connection's settings and bind its project credential provider. */
    public static MailgunClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration selected =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                entry ->
                                        "mailgun".equals(entry.getConnectorId())
                                                && connectionName.equals(entry.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () ->
                                        new IllegalArgumentException(
                                                "Mailgun connection is missing"));
        if (!"mailgun".equals(selected.getProvider()))
            throw new IllegalArgumentException("Mailgun connection provider differs");
        long timeout = 15000000000L;
        String baseUrl = BASE_URL;
        long limit = 1048576;
        Iterator<Map.Entry<String, JsonNode>> fields = selected.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "baseUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid Mailgun base URL");
                    if (!value.textValue().isEmpty()) baseUrl = value.textValue();
                    break;
                case "timeout":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Mailgun timeout setting");
                    if (value.longValue() != 0) timeout = value.longValue();
                    break;
                case "maxResponseBytes":
                    if (value.isTextual() && value.textValue().isEmpty()) break;
                    if (!value.isIntegralNumber() || !value.canConvertToLong())
                        throw new IllegalArgumentException("Invalid Mailgun response limit");
                    if (value.longValue() != 0) limit = value.longValue();
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Mailgun configuration field");
            }
        }
        ProjectCredentialProvider<SecretString> provider =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey("mailgun", connectionName),
                        material -> {
                            JsonNode token = material.get("api_key");
                            if (material.size() != 1
                                    || token == null
                                    || !token.isTextual()
                                    || token.textValue().isEmpty())
                                throw new IllegalArgumentException("Invalid Mailgun credentials");
                            return new SecretString(token.textValue());
                        },
                        null);
        return new MailgunClient(
                provider,
                baseUrl,
                new ProviderHttpClient(
                        Duration.ofNanos(timeout),
                        baseUrl.startsWith("http://")
                                ? AddressPolicy.PRIVATE_NETWORK_HTTP
                                : AddressPolicy.PUBLIC_HTTPS),
                limit);
    }

    /** Read events for a verified sending domain. */
    public Query<GetEventsInput, EventsOutput> getEvents() {
        return new MailgunQuery<>(
                this,
                "getEvents",
                new EventsOutput(Collections.emptyList()),
                MailboxPages::eventsPath,
                MailboxPages::events);
    }

    /** Read a page of account sending domains. */
    public Query<ListDomainsInput, DomainsOutput> listDomains() {
        return new MailgunQuery<>(
                this,
                "listDomains",
                new DomainsOutput(Collections.emptyList(), 0),
                MailboxPages::domainsPath,
                MailboxPages::domains);
    }

    /** Queue one message with a durable send budget. */
    public Mutation<SendMessageInput, SentMessage> sendMessage() {
        return new SendMessageOperation(this);
    }

    static <T> T definition(String name, Class<T> type) {
        try {
            return JSON.treeToValue(DEFINITIONS.required(name), type);
        } catch (IOException error) {
            throw new IllegalStateException("Invalid Mailgun operation definition", error);
        }
    }

    ProviderHttpResponse send(Call call, String method, String path, byte[] body)
            throws IOException, InterruptedException {
        return send(call, method, path, body, null);
    }

    SecretString resolveKey(Call call) throws CredentialFailure, InterruptedException {
        SecretString key;
        try {
            key = credentials.resolve(call);
        } catch (IOException | RuntimeException error) {
            throw new CredentialFailure();
        }
        if (key == null || !ProviderHttp.isHeaderSafeCredential(key.reveal()))
            throw new CredentialFailure();
        return key;
    }

    ProviderHttpResponse send(
            Call call, String method, String path, byte[] body, String contentType)
            throws IOException, InterruptedException {
        SecretString key = resolveKey(call);
        String basic =
                Base64.getEncoder()
                        .encodeToString(("api:" + key.reveal()).getBytes(StandardCharsets.UTF_8));
        ProviderHttpRequest.Builder request =
                ProviderHttpRequest.newBuilder(method, baseUrl + path)
                        .header("Accept", "application/json")
                        .header("Authorization", "Basic " + basic);
        if (body != null) request.header("Content-Type", contentType).body(body);
        return transport.send(request.build());
    }

    static final class CredentialFailure extends IOException {}

    static Duration retryDelay(ProviderHttpResponse response) {
        return ProviderHttp.parseRetryAfter(
                response.getHeaders().first("Retry-After"), Instant.now());
    }

    long byteLimit() {
        return byteLimit;
    }

    private static JsonNode readResource(String name) {
        try (InputStream in =
                MailgunClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/mailgun/" + name)) {
            return JSON.readTree(Objects.requireNonNull(in));
        } catch (IOException e) {
            throw new IllegalStateException("Invalid Mailgun resource", e);
        }
    }
}
