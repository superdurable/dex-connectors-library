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

/** Redirect-safe Trello board and card API binding with per-attempt credentials. */
public final class TrelloClient {
    static final String PROVIDER = "trello";
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final Duration DEFAULT_POLL_INTERVAL = Duration.ofSeconds(30);
    private static final Duration TIMEOUT = Duration.ofSeconds(20);
    private static final Pattern REQUEST_ID = Pattern.compile("[A-Za-z0-9-]{1,64}");
    private static final JsonNode DEFINITIONS = definitionsResource();
    private final String endpoint;
    private final long maximumBytes;
    private final CredentialProvider<TrelloCredentials> credentials;
    private final ProviderHttpTransport transport;
    final Duration pollInterval;
    final TrelloPollQuota pollQuota = new TrelloPollQuota();

    /**
     * Bind an endpoint and Trello credentials. An empty endpoint selects Trello's public API. HTTP
     * is restricted to loopback. Zero response bytes selects 4 MiB.
     */
    public TrelloClient(
            String endpoint, long maximumBytes, CredentialProvider<TrelloCredentials> credentials) {
        this(endpoint, maximumBytes, DEFAULT_POLL_INTERVAL, credentials);
    }

    /**
     * Bind an endpoint, response byte limit, and polling interval. Zero interval uses 30 seconds.
     * Other intervals must be at least ten seconds.
     */
    public TrelloClient(
            String endpoint,
            long maximumBytes,
            Duration pollInterval,
            CredentialProvider<TrelloCredentials> credentials) {
        this(
                providerEndpoint(endpoint),
                maximumBytes,
                credentials,
                httpClient(providerEndpoint(endpoint)),
                pollInterval);
    }

    TrelloClient(
            String endpoint,
            long maximumBytes,
            CredentialProvider<TrelloCredentials> credentials,
            ProviderHttpTransport transport) {
        this(endpoint, maximumBytes, credentials, transport, DEFAULT_POLL_INTERVAL);
    }

    TrelloClient(
            String endpoint,
            long maximumBytes,
            CredentialProvider<TrelloCredentials> credentials,
            ProviderHttpTransport transport,
            Duration pollInterval) {
        this.endpoint = validateEndpoint(endpoint);
        if (maximumBytes < 0) throw new IllegalArgumentException("Invalid Trello response limit");
        this.maximumBytes = maximumBytes == 0 ? 4L << 20 : maximumBytes;
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.pollInterval = pollInterval.isZero() ? DEFAULT_POLL_INTERVAL : pollInterval;
        if (this.pollInterval.compareTo(Duration.ofSeconds(10)) < 0
                || this.pollInterval.compareTo(Duration.ofNanos(Long.MAX_VALUE)) > 0) {
            throw new IllegalArgumentException(
                    "Trello poll interval must be at least ten seconds and fit in nanoseconds");
        }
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
        ProjectCredentialProvider<TrelloCredentials> key =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey(PROVIDER, name),
                        material ->
                                new TrelloCredentials(
                                        new SecretString(requiredCredential(material, "api_key")),
                                        new SecretString(requiredCredential(material, "token"))),
                        null);
        return new TrelloClient(
                endpoint, maximumBytes, key, httpClient(endpoint), Duration.ofNanos(interval));
    }

    /** Read one Trello card including its public member profiles and list. */
    public Query<GetCardInput, Card> getCard() {
        return new CardQueries.Get(this);
    }

    /** List one bounded page from a Trello board or list, with optional due filters. */
    public Query<ListCardsInput, ListCardsOutput> listCards() {
        return new CardQueries.ListPage(this);
    }

    /** Create a card with the configured cap on possible sends. */
    public Mutation<CreateCardInput, CreateCardOutput> createCard() {
        return new CardWrites.Create(this);
    }

    /** Apply changes to a card and confirm them by reading the card back. */
    public Mutation<UpdateCardInput, UpdateCardOutput> updateCard() {
        return new UpdateCardOperation(this);
    }

    /** Add a comment with the configured cap on possible sends. */
    public Mutation<AddCommentInput, AddCommentOutput> addComment() {
        return new CardWrites.Comment(this);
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
        if (nanos <= 0) return new Exchange(0, null, null, FailureKind.AVAILABILITY, true, false);
        ProviderHttpResponse response;
        try {
            ProviderHttpRequest.Builder request =
                    ProviderHttpRequest.newBuilder(method, endpoint + path)
                            .header("Accept", "application/json")
                            .header("Authorization", session.authorization)
                            .timeout(Duration.ofNanos(Math.min(nanos, TIMEOUT.toNanos())));
            if (body != null) request.header("Content-Type", "application/json").body(body);
            response = transport.send(request.build());
        } catch (AddressRefusalException refused) {
            return new Exchange(0, null, null, FailureKind.TRANSPORT, true, false);
        } catch (ProviderTransportException failed) {
            Integer status = failed.getStatusCode();
            return new Exchange(
                    status == null ? 0 : status,
                    failed.getHeaders(),
                    null,
                    FailureKind.TRANSPORT,
                    failed.isProvablyNotSent(),
                    true);
        } catch (IOException failed) {
            return new Exchange(0, null, null, FailureKind.TRANSPORT, false, true);
        } catch (IllegalArgumentException invalid) {
            return new Exchange(0, null, null, FailureKind.LOCAL_DEFECT, true, false);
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
            String lower = status == 400 ? text.toLowerCase(java.util.Locale.ROOT) : "";
            return new Exchange(
                    status,
                    headers,
                    document,
                    null,
                    false,
                    false,
                    lower.contains("since") || lower.contains("before"));
        } catch (BodyTooLargeException oversized) {
            return new Exchange(status, headers, null, FailureKind.RESPONSE_TOO_LARGE, false, true);
        } catch (IOException failed) {
            return new Exchange(status, headers, null, FailureKind.TRANSPORT, false, true);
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

    static MutationDefinition mutationDefinition(String operation) {
        try {
            MutationDefinition definition =
                    JSON.treeToValue(DEFINITIONS.required(operation), MutationDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Trello mutation definition", invalid);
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
        final boolean wasNotSent;
        final boolean hasIncompleteBody;
        final boolean rejectedCursor;

        Exchange(int status, ProviderHttpHeaders headers, JsonNode body, FailureKind readError) {
            this(status, headers, body, readError, false, false);
        }

        Exchange(
                int status,
                ProviderHttpHeaders headers,
                JsonNode body,
                FailureKind readError,
                boolean wasNotSent,
                boolean hasIncompleteBody) {
            this(status, headers, body, readError, wasNotSent, hasIncompleteBody, false);
        }

        Exchange(
                int status,
                ProviderHttpHeaders headers,
                JsonNode body,
                FailureKind readError,
                boolean wasNotSent,
                boolean hasIncompleteBody,
                boolean rejectedCursor) {
            this.status = status;
            this.headers = headers == null ? ProviderHttpHeaders.EMPTY : headers;
            this.body = body;
            this.readError = readError;
            this.wasNotSent = wasNotSent;
            this.hasIncompleteBody = hasIncompleteBody;
            this.rejectedCursor = rejectedCursor;
        }

        boolean accepted() {
            return status >= 200 && status < 300;
        }

        boolean successful() {
            return accepted() && readError == null && body != null;
        }

        boolean shouldRetryRead() {
            FailureKind kind = readKind();
            return kind == FailureKind.TRANSPORT
                    || kind == FailureKind.RATE_LIMIT
                    || kind == FailureKind.AVAILABILITY;
        }

        Failure readFailure(String operation) {
            FailureKind kind = readKind();
            String message =
                    status == 0 ? "Trello exchange failed" : "Trello returned HTTP " + status;
            return TrelloClient.failure(operation, kind, message);
        }

        Duration readRetryDelay() {
            return status == 408 || status == 429 || status >= 500 ? retryDelay() : Duration.ZERO;
        }

        private FailureKind readKind() {
            if (status == 0) return readError == null ? FailureKind.TRANSPORT : readError;
            if (accepted()) return readError == null ? FailureKind.PROTOCOL : readError;
            return statusKind();
        }

        boolean definitelyRefused() {
            if (hasIncompleteBody) return false;
            switch (status) {
                case 400:
                case 401:
                case 403:
                case 404:
                case 411:
                case 413:
                case 414:
                case 415:
                case 422:
                    return true;
                default:
                    return false;
            }
        }

        FailureKind kind() {
            if (status == 429 || status == 503 || readError == null) return statusKind();
            return readError;
        }

        private FailureKind statusKind() {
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
                    return status >= 400 && status < 500
                            ? FailureKind.PROVIDER_REJECTION
                            : FailureKind.PROTOCOL;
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
