// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webhook;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.webhooktrigger.*;

import java.io.*;
import java.net.URI;
import java.time.*;
import java.util.*;

/** HTTPS webhook destination and call-time signing credentials. */
public final class WebhookClient {
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    static final MutationDefinition DEFINITION = definition();
    final String url;
    final long maxBodyBytes;
    final CredentialProvider<SecretString> credentials;
    final ProviderHttpTransport http;
    final Clock clock;
    private final RequestVerifier requestVerifier;
    private final RequestEventDecoder requestDecoder;

    /**
     * Bind a configured receiver, body byte limit, credential provider, transport and signing
     * clock.
     */
    public WebhookClient(
            CredentialProvider<SecretString> credentials,
            String url,
            long maxBodyBytes,
            ProviderHttpTransport http,
            Clock clock) {
        this(
                credentials,
                JSON.createObjectNode()
                        .put("deliveryUrl", url == null ? "" : url)
                        .put("maxBodyBytes", maxBodyBytes),
                http,
                clock);
    }

    /** Bind incoming authentication and event fields alongside outgoing delivery settings. */
    public WebhookClient(
            CredentialProvider<SecretString> credentials,
            JsonNode config,
            ProviderHttpTransport http,
            Clock clock) {
        this.requestVerifier = new RequestVerifier(config);
        this.requestDecoder = new RequestEventDecoder(config);
        String url = config.path("deliveryUrl").asText("");
        long maxBodyBytes = config.path("maxBodyBytes").asLong(0);
        this.credentials = Objects.requireNonNull(credentials);
        this.http = Objects.requireNonNull(http);
        this.clock = Objects.requireNonNull(clock);
        this.url = url == null ? "" : url;
        if (!this.url.isEmpty()) {
            try {
                URI uri = new URI(this.url);
                if (!"https".equalsIgnoreCase(uri.getScheme())
                        || uri.getHost() == null
                        || uri.getRawUserInfo() != null
                        || uri.getRawFragment() != null
                        || !this.url.matches("[!-~]+"))
                    throw new IllegalArgumentException("Invalid HTTPS webhook URL");
            } catch (java.net.URISyntaxException e) {
                throw new IllegalArgumentException("Invalid HTTPS webhook URL");
            }
        }
        if (maxBodyBytes < 0) throw new IllegalArgumentException("Negative webhook payload size");
        this.maxBodyBytes = maxBodyBytes == 0 ? 1 << 20 : maxBodyBytes;
    }

    /**
     * Bind a project connection using its current signing credentials and a 25-second HTTPS
     * transport.
     */
    public static WebhookClient fromProject(LoadedProject project, String name) {
        ConnectionConfiguration entry =
                project.getConfiguration().getConnections().stream()
                        .filter(
                                c ->
                                        "webhook".equals(c.getConnectorId())
                                                && name.equals(c.getConnectionName()))
                        .findFirst()
                        .orElseThrow(
                                () -> new IllegalArgumentException("Missing webhook connection"));
        if (!"webhook".equals(entry.getProvider()))
            throw new IllegalArgumentException("Webhook provider differs");
        JsonNode config = entry.getConfiguration();
        ConnectionKey key = new ConnectionKey("webhook", name);
        CredentialProvider<SecretString> credentials =
                call -> {
                    if (!name.equals(call.getConnection().getName())
                            || !"webhook".equals(call.getOperation().getConnectorId()))
                        throw new IllegalArgumentException(
                                "Webhook call differs from project connection");
                    JsonNode fields = project.resolveCredential(key, call.getId().value());
                    if (fields.size() != 1 || !fields.path("signing_secret").isTextual())
                        throw new IllegalArgumentException("Invalid webhook signing material");
                    return new SecretString(fields.get("signing_secret").textValue());
                };
        return new WebhookClient(
                credentials,
                config,
                new ProviderHttpClient(Duration.ofSeconds(25), AddressPolicy.PRIVATE_NETWORK_HTTP),
                Clock.systemUTC());
    }

    private static String header(String name) {
        String trimmed = name.trim();
        if (!trimmed.matches("[!#$%&'*+.^_`|~0-9A-Za-z-]+"))
            throw new IllegalArgumentException("Invalid webhook header name");
        return trimmed.toLowerCase(Locale.ROOT);
    }

    static void validateConfig(JsonNode config) {
        Iterator<Map.Entry<String, JsonNode>> fields = config.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            switch (field.getKey()) {
                case "maxBodyBytes":
                case "timestampToleranceSeconds":
                    if (!value.isIntegralNumber()
                            || !value.canConvertToLong()
                            || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid numeric webhook setting");
                    break;
                case "forwardedHeaders":
                    if (!value.isArray())
                        throw new IllegalArgumentException("Invalid forwarded headers");
                    break;
                case "verification":
                case "signatureHeader":
                case "signaturePrefix":
                case "signatureEncoding":
                case "tokenHeader":
                case "eventIdHeader":
                case "eventIdPointer":
                case "deliveryUrl":
                    if (!value.isTextual())
                        throw new IllegalArgumentException("Invalid webhook string setting");
                    break;
                default:
                    throw new IllegalArgumentException("Unknown webhook setting");
            }
        }
        if (!Arrays.asList("", "hmacSha256", "standardWebhooks", "sharedToken")
                        .contains(config.path("verification").asText(""))
                || !Arrays.asList("", "hex", "base64")
                        .contains(config.path("signatureEncoding").asText("")))
            throw new IllegalArgumentException("Invalid verification settings");
        if (config.path("signaturePrefix").asText("").chars().anyMatch(c -> c < 32 || c == 127))
            throw new IllegalArgumentException("Invalid signature prefix");
        String pointer = config.path("eventIdPointer").asText("");
        if (!pointer.isEmpty()
                && (!pointer.startsWith("/")
                        || java.util.regex.Pattern.compile("~(?![01])").matcher(pointer).find()))
            throw new IllegalArgumentException("Invalid event ID pointer");
        Set<String> denied =
                new HashSet<>(
                        Arrays.asList(
                                "authorization",
                                "proxy-authorization",
                                "cookie",
                                "set-cookie",
                                "webhook-signature"));
        String signature = config.path("signatureHeader").asText(""),
                token = config.path("tokenHeader").asText("");
        denied.add(header(signature.isEmpty() ? "X-Signature-256" : signature));
        denied.add(header(token.isEmpty() ? "X-Webhook-Token" : token));
        if (!config.path("eventIdHeader").asText("").isEmpty())
            header(config.get("eventIdHeader").textValue());
        for (JsonNode item : config.path("forwardedHeaders"))
            if (!item.isTextual() || denied.contains(header(item.asText())))
                throw new IllegalArgumentException("Invalid forwarded header");
    }

    /** Construct one endpoint per connection and register all binding sources on that endpoint. */
    public WebhookEndpoint<SecretString, WebhookRequestEvent> requestReceivedEndpoint(String name) {
        return new WebhookEndpoint<>(
                WebhookEndpointConfig.newBuilder(
                                "webhook",
                                "requestReceived",
                                new ConnectionRef("webhook", name),
                                credentials,
                                requestVerifier,
                                requestDecoder,
                                (int) Math.min(Integer.MAX_VALUE, maxBodyBytes))
                        .clock(clock)
                        .build());
    }

    /** Create a signed event Mutation for a Dex Step. */
    public Mutation<SendEventInput, SendEventOutput> sendEvent() {
        return new SendEventOperation(this);
    }

    private static MutationDefinition definition() {
        try (InputStream stream =
                WebhookClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/superdurable/webhook/operation-definitions.json")) {
            MutationDefinition d =
                    JSON.treeToValue(
                            JSON.readTree(Objects.requireNonNull(stream)).required("sendEvent"),
                            MutationDefinition.class);
            d.validate();
            return d;
        } catch (IOException e) {
            throw new IllegalStateException("Invalid sendEvent definition", e);
        }
    }
}
