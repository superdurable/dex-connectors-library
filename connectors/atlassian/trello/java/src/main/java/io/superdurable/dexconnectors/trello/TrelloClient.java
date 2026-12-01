// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.Iterator;
import java.util.Objects;
import java.util.regex.Pattern;

/** Redirect-safe Trello helpdesk API binding with per-attempt credentials. */
public final class TrelloClient {
    static final String PROVIDER = "trello";
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final Duration TIMEOUT = Duration.ofSeconds(20);
    private static final Pattern REQUEST_ID = Pattern.compile("[A-Za-z0-9-]{1,64}");
    private static final JsonNode DEFINITIONS = definitionsResource();
    private final String endpoint;
    private final long maximumBytes;
    private final CredentialProvider<TrelloCredentials> credentials;
    private final ProviderHttpTransport transport;

    /**
     * Bind an endpoint and Trello credentials. An empty endpoint selects Trello's public API. HTTP
     * is restricted to loopback. Zero response bytes selects 4 MiB.
     */
    public TrelloClient(
            String endpoint, long maximumBytes, CredentialProvider<TrelloCredentials> credentials) {
        this(
                providerEndpoint(endpoint),
                maximumBytes,
                credentials,
                httpClient(providerEndpoint(endpoint)));
    }

    TrelloClient(
            String endpoint,
            long maximumBytes,
            CredentialProvider<TrelloCredentials> credentials,
            ProviderHttpTransport transport) {
        this.endpoint = validateEndpoint(endpoint);
        if (maximumBytes < 0) throw new IllegalArgumentException("Invalid Trello response limit");
        this.maximumBytes = maximumBytes == 0 ? 4L << 20 : maximumBytes;
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
    }

    /** Load a project's Trello connection and bind its credentials, including shared agents. */
    public static TrelloClient fromProject(LoadedProject project, String name) {
        ConnectionConfiguration selected = null;
        for (ConnectionConfiguration entry : project.getConfiguration().getConnections()) {
            if (!PROVIDER.equals(entry.getConnectorId()) || !name.equals(entry.getConnectionName()))
                continue;
            if (selected != null || !PROVIDER.equals(entry.getProvider()))
                throw new IllegalArgumentException("Invalid Trello project connection");
            selected = entry;
        }
        if (selected == null) throw new IllegalArgumentException("Missing Trello connection");
        JsonNode settings = selected.getConfiguration();
        JsonNode endpointSetting = settings.path("endpoint");
        if (!endpointSetting.isMissingNode()
                && !endpointSetting.isNull()
                && !endpointSetting.isTextual())
            throw new IllegalArgumentException("Invalid Trello endpoint");
        String endpoint = providerEndpoint(endpointSetting.asText(""));
        long maximumBytes = optionalNumber(settings.path("maxResponseBytes"));
        long interval = optionalNumber(settings.path("pollInterval"));
        if (interval != 0 && interval < Duration.ofSeconds(10).toNanos())
            throw new IllegalArgumentException("Trello poll interval must be at least ten seconds");
        ProjectCredentialProvider<TrelloCredentials> key =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey(PROVIDER, name),
                        material ->
                                new TrelloCredentials(
                                        new SecretString(requiredCredential(material, "api_key")),
                                        new SecretString(requiredCredential(material, "token"))),
                        null);
        return new TrelloClient(endpoint, maximumBytes, key, httpClient(endpoint));
    }

    /** Read one Trello card including its public member profiles and list. */
    public Query<GetCardInput, Card> getCard() {
        return new CardQueries.Get(this);
    }

    /** List one bounded page from a Trello board or list, with optional due filters. */
    public Query<ListCardsInput, ListCardsOutput> listCards() {
        return new CardQueries.ListPage(this);
    }

    Session startSession(Call call) throws SessionFailure, InterruptedException {
        try {
            TrelloCredentials resolved = credentials.resolve(call);
            if (resolved == null) throw new IllegalArgumentException();
            String key = resolved.apiKey.reveal();
            String token = resolved.token.reveal();
            if (!headerSafe(key) || !headerSafe(token)) throw new IllegalArgumentException();
            return new Session(key, token);
        } catch (ObjectNotFoundException
                | ConnectionNotSelectedException
                | CredentialBrokerRejectedException
                | IllegalArgumentException invalid) {
            throw new SessionFailure(
                    "defect",
                    FailureKind.AUTHENTICATION,
                    "Trello connection credentials are unavailable");
        } catch (IOException unavailable) {
            throw new SessionFailure(
                    "",
                    FailureKind.AVAILABILITY,
                    "Trello connection credentials could not be read");
        }
    }

    Exchange exchange(Session session, String method, String path, byte[] body, long deadline)
            throws InterruptedException {
        long nanos = Math.min(deadline, session.deadline) - System.nanoTime();
        if (nanos <= 0) return new Exchange(0, null, null, FailureKind.AVAILABILITY);
        ProviderHttpResponse response;
        try {
            ProviderHttpRequest.Builder request =
                    ProviderHttpRequest.newBuilder(method, endpoint + path)
                            .header("Accept", "application/json")
                            .header("Authorization", session.authorization)
                            .timeout(Duration.ofNanos(Math.min(nanos, TIMEOUT.toNanos())));
            if (body != null) request.header("Content-Type", "application/json").body(body);
            response = transport.send(request.build());
        } catch (ProviderTransportException failed) {
            Integer status = failed.getStatusCode();
            return new Exchange(
                    status == null ? 0 : status, failed.getHeaders(), null, FailureKind.TRANSPORT);
        } catch (IOException failed) {
            return new Exchange(0, null, null, FailureKind.TRANSPORT);
        } catch (IllegalArgumentException invalid) {
            return new Exchange(0, null, null, FailureKind.LOCAL_DEFECT);
        }
        int status = response.getStatusCode();
        ProviderHttpHeaders headers = response.getHeaders();
        boolean success = status >= 200 && status < 300;
        try {
            byte[] content = response.readBoundedBody(success ? maximumBytes : 64L << 10);
            String text = new String(content, StandardCharsets.UTF_8);
            if (session.containsSecret(text))
                return new Exchange(status, headers, null, success ? FailureKind.PROTOCOL : null);
            JsonNode document = null;
            try {
                document = JSON.readTree(content);
            } catch (IOException malformed) {
                // Keep the status even if the provider returned a non-JSON body.
            }
            if (document != null && session.containsSecret(document))
                return new Exchange(status, headers, null, success ? FailureKind.PROTOCOL : null);
            return new Exchange(
                    status,
                    headers,
                    document,
                    success && document == null ? FailureKind.PROTOCOL : null);
        } catch (BodyTooLargeException oversized) {
            return new Exchange(
                    status, headers, null, success ? FailureKind.RESPONSE_TOO_LARGE : null);
        } catch (IOException failed) {
            return new Exchange(status, headers, null, FailureKind.TRANSPORT);
        }
    }

    static QueryDefinition queryDefinition(String operation) {
        try {
            QueryDefinition definition =
                    JSON.treeToValue(DEFINITIONS.required(operation), QueryDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Trello query definition", invalid);
        }
    }

    static Receipt receipt(Call call, String id, Exchange exchange, Session session) {
        String requestId = exchange.headers.first("Atl-Request-Id");
        if (requestId == null
                || !REQUEST_ID.matcher(requestId).matches()
                || session.containsSecret(requestId)) requestId = "";
        return new Receipt(
                call.getId(),
                PROVIDER,
                Rfc3339NanoTimestamp.fromInstant(Instant.now()),
                call.getIdempotencyKey(),
                session.containsSecret(id) ? "" : id,
                requestId,
                null);
    }

    static Failure failure(String operation, FailureKind kind, String message) {
        return new Failure(kind, PROVIDER, operation, message);
    }

    static final class Session {
        private final String key;
        private final String token;
        private final String authorization;
        final long deadline = System.nanoTime() + Duration.ofSeconds(29).toNanos();

        Session(String key, String token) {
            this.key = key;
            this.token = token;
            this.authorization =
                    "OAuth oauth_consumer_key=\"" + key + "\", oauth_token=\"" + token + "\"";
        }

        boolean containsSecret(String value) {
            return value.contains(key) || value.contains(token);
        }

        boolean containsSecret(JsonNode document) {
            if (document.isTextual()) return containsSecret(document.textValue());
            Iterator<String> fields = document.fieldNames();
            while (fields.hasNext()) if (containsSecret(fields.next())) return true;
            for (JsonNode child : document) if (containsSecret(child)) return true;
            return false;
        }
    }

    static final class SessionFailure extends Exception {
        private static final long serialVersionUID = 1L;
        final String branch;
        final FailureKind kind;

        SessionFailure(String branch, FailureKind kind, String message) {
            super(message);
            this.branch = branch;
            this.kind = kind;
        }
    }

    static final class Exchange {
        final int status;
        final ProviderHttpHeaders headers;
        final JsonNode body;
        final FailureKind readError;

        Exchange(int status, ProviderHttpHeaders headers, JsonNode body, FailureKind readError) {
            this.status = status;
            this.headers = headers == null ? ProviderHttpHeaders.EMPTY : headers;
            this.body = body;
            this.readError = readError;
        }

        boolean accepted() {
            return status >= 200 && status < 300;
        }

        boolean successful() {
            return accepted() && readError == null;
        }

        boolean shouldRetry() {
            FailureKind kind = kind();
            return kind == FailureKind.TRANSPORT
                    || kind == FailureKind.RATE_LIMIT
                    || kind == FailureKind.AVAILABILITY;
        }

        FailureKind kind() {
            if (readError != null) return readError;
            switch (status) {
                case 400:
                    return FailureKind.VALIDATION;
                case 401:
                    return FailureKind.AUTHENTICATION;
                case 403:
                    return FailureKind.AUTHORIZATION;
                case 404:
                    return FailureKind.NOT_FOUND;
                case 409:
                    return FailureKind.CONFLICT;
                case 429:
                    return FailureKind.RATE_LIMIT;
                default:
                    if (status == 408 || status >= 500) return FailureKind.AVAILABILITY;
                    return status >= 300 && status < 400
                            ? FailureKind.PROTOCOL
                            : FailureKind.PROVIDER_REJECTION;
            }
        }

        Failure failure(String operation) {
            String message =
                    readError == null ? "Trello returned HTTP " + status : "Trello exchange failed";
            return TrelloClient.failure(operation, kind(), message);
        }

        Duration retryDelay() {
            Duration delay =
                    ProviderHttp.parseRetryAfter(headers.first("Retry-After"), Instant.now());
            return status == 429 && delay.isZero() ? Duration.ofSeconds(10) : delay;
        }
    }

    private static String requiredCredential(JsonNode fields, String field) {
        JsonNode value = fields.path(field);
        if (!value.isTextual()) throw new IllegalArgumentException("Missing Trello credential");
        return value.textValue();
    }

    private static boolean headerSafe(String value) {
        return ProviderHttp.isHeaderSafeCredential(value)
                && value.indexOf('"') < 0
                && value.indexOf('\\') < 0
                && value.indexOf(',') < 0;
    }

    private static String providerEndpoint(String endpoint) {
        return endpoint == null || endpoint.isEmpty() ? "https://api.trello.com/1" : endpoint;
    }

    private static ProviderHttpTransport httpClient(String endpoint) {
        return new ProviderHttpClient(
                TIMEOUT,
                validateEndpoint(endpoint).startsWith("http://")
                        ? AddressPolicy.LOOPBACK_ONLY
                        : AddressPolicy.PUBLIC_HTTPS);
    }

    private static String validateEndpoint(String value) {
        if (value.indexOf('\\') >= 0)
            throw new IllegalArgumentException("Invalid Trello API endpoint");
        return ProviderHttp.validateBaseUrl(value);
    }

    private static long optionalNumber(JsonNode value) {
        if (value.isMissingNode()
                || value.isNull()
                || (value.isTextual() && value.asText().isEmpty())) return 0;
        if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid numeric Trello connection setting");
        return value.longValue();
    }

    private static JsonNode definitionsResource() {
        try (InputStream stream =
                TrelloClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/atlassian/trello/operation-definitions.json")) {
            if (stream == null) throw new IllegalStateException("Missing Trello definitions");
            return JSON.readTree(stream);
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Trello definitions", invalid);
        }
    }
}
