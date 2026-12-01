// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.io.InputStream;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.Base64;
import java.util.Iterator;
import java.util.Objects;
import java.util.regex.Pattern;

/** Redirect-safe Freshdesk helpdesk API binding with per-attempt credentials. */
public final class FreshdeskClient {
    static final String PROVIDER = "freshdesk";
    static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final Duration DEFAULT_POLL_INTERVAL = Duration.ofMinutes(1);
    private static final Duration TIMEOUT = Duration.ofSeconds(12);
    private static final Pattern DOMAIN = Pattern.compile("[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?");
    private static final Pattern REQUEST_ID = Pattern.compile("[A-Za-z0-9._:-]{1,128}");
    private static final JsonNode DEFINITIONS = definitionsResource();
    private final String endpoint;
    private final long maximumBytes;
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport transport;
    final Duration pollInterval;
    final FreshdeskPollQuota pollQuota = new FreshdeskPollQuota();

    /** Bind a helpdesk domain and agent API key provider. Zero response bytes selects 4 MiB. */
    public FreshdeskClient(
            String domain, long maximumBytes, CredentialProvider<SecretString> credentials) {
        this(
                providerEndpoint(domain),
                maximumBytes,
                credentials,
                new ProviderHttpClient(TIMEOUT, AddressPolicy.PUBLIC_HTTPS));
    }

    FreshdeskClient(
            String endpoint,
            long maximumBytes,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport) {
        this(endpoint, maximumBytes, credentials, transport, DEFAULT_POLL_INTERVAL);
    }

    FreshdeskClient(
            String endpoint,
            long maximumBytes,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            Duration pollInterval) {
        this.endpoint = validateEndpoint(endpoint);
        if (maximumBytes < 0)
            throw new IllegalArgumentException("Invalid Freshdesk response limit");
        this.maximumBytes = maximumBytes == 0 ? 4L << 20 : maximumBytes;
        this.credentials = Objects.requireNonNull(credentials);
        this.transport = Objects.requireNonNull(transport);
        this.pollInterval = Objects.requireNonNull(pollInterval);
    }

    /** Load a project's Freshdesk connection and bind its credentials, including shared agents. */
    public static FreshdeskClient fromProject(LoadedProject project, String name) {
        ConnectionConfiguration selected = null;
        for (ConnectionConfiguration entry : project.getConfiguration().getConnections()) {
            if (!PROVIDER.equals(entry.getConnectorId()) || !name.equals(entry.getConnectionName()))
                continue;
            if (selected != null || !PROVIDER.equals(entry.getProvider()))
                throw new IllegalArgumentException("Invalid Freshdesk project connection");
            selected = entry;
        }
        if (selected == null) throw new IllegalArgumentException("Missing Freshdesk connection");
        JsonNode settings = selected.getConfiguration();
        JsonNode domain = settings.path("domain");
        if (!domain.isTextual()) throw new IllegalArgumentException("Freshdesk domain is required");
        long maximumBytes = optionalNumber(settings.path("maxResponseBytes"));
        long interval = optionalNumber(settings.path("pollInterval"));
        if (interval != 0 && interval < Duration.ofSeconds(10).toNanos())
            throw new IllegalArgumentException(
                    "Freshdesk poll interval must be at least ten seconds");
        ProjectCredentialProvider<SecretString> key =
                new ProjectCredentialProvider<>(
                        project.getConnections(),
                        new ConnectionKey(PROVIDER, name),
                        material -> {
                            JsonNode value = material.path("api_key");
                            if (!value.isTextual())
                                throw new IllegalArgumentException("Freshdesk API key is missing");
                            return new SecretString(value.textValue());
                        },
                        null);
        return new FreshdeskClient(
                providerEndpoint(domain.textValue()),
                maximumBytes,
                key,
                new ProviderHttpClient(TIMEOUT, AddressPolicy.PUBLIC_HTTPS),
                interval == 0 ? DEFAULT_POLL_INTERVAL : Duration.ofNanos(interval));
    }

    /** Read one ticket, its requester, and a bounded conversation page. */
    public Query<GetTicketInput, TicketDetails> getTicket() {
        return new TicketQueries.Get(this);
    }

    /** Search one page of tickets with typed filters and optional contact lookup. */
    public Query<SearchTicketsInput, SearchTicketsOutput> searchTickets() {
        return new TicketQueries.Search(this);
    }

    /** Reconcile one ticket's assignments, status, priority, or tags. */
    public Mutation<UpdateTicketInput, UpdateTicketOutput> updateTicket() {
        return new UpdateTicketOperation(this);
    }

    /** Create a ticket with a bounded send count and read-back by provider ID. */
    public Mutation<CreateTicketInput, CreateTicketOutput> createTicket() {
        return new CreateTicketOperation(this);
    }

    /** Add a private note or a public reply under a durable dispatch checkpoint. */
    public Mutation<AddNoteInput, AddNoteOutput> addNote() {
        return new AddNoteOperation(this);
    }

    Session startSession(Call call) throws SessionFailure, InterruptedException {
        try {
            SecretString key = credentials.resolve(call);
            String value = key == null ? "" : key.reveal();
            if (!ProviderHttp.isHeaderSafeCredential(value) || value.indexOf(':') >= 0)
                throw new IllegalArgumentException();
            return new Session(value);
        } catch (ObjectNotFoundException
                | ConnectionNotSelectedException
                | CredentialBrokerRejectedException
                | IllegalArgumentException invalid) {
            throw new SessionFailure(
                    "defect",
                    FailureKind.AUTHENTICATION,
                    "Freshdesk connection credentials are unavailable");
        } catch (IOException unavailable) {
            throw new SessionFailure(
                    "",
                    FailureKind.AVAILABILITY,
                    "Freshdesk connection credentials could not be read");
        }
    }

    Exchange exchange(Session session, String method, String path, byte[] body, long deadline)
            throws InterruptedException {
        long nanos = Math.min(deadline, session.deadline) - System.nanoTime();
        if (nanos <= 0) return new Exchange(0, null, null, FailureKind.AVAILABILITY, true, true);
        ProviderHttpResponse response;
        try {
            ProviderHttpRequest.Builder request =
                    ProviderHttpRequest.newBuilder(method, endpoint + path)
                            .header("Accept", "application/json")
                            .header("Authorization", "Basic " + session.encoded)
                            .timeout(Duration.ofNanos(Math.min(nanos, TIMEOUT.toNanos())));
            if (body != null) request.header("Content-Type", "application/json").body(body);
            response = transport.send(request.build());
        } catch (AddressRefusalException refused) {
            return Exchange.interrupted(0, null, true);
        } catch (ProviderTransportException failed) {
            Integer status = failed.getStatusCode();
            return Exchange.interrupted(
                    status == null ? 0 : status, failed.getHeaders(), failed.isProvablyNotSent());
        } catch (IOException failed) {
            return Exchange.interrupted(0, null, false);
        } catch (IllegalArgumentException invalid) {
            return new Exchange(0, null, null, FailureKind.LOCAL_DEFECT, true, true);
        }
        int status = response.getStatusCode();
        ProviderHttpHeaders headers = response.getHeaders();
        boolean success = status >= 200 && status < 300;
        try {
            byte[] content = response.readBoundedBody(maximumBytes);
            if (session.containsSecret(new String(content, StandardCharsets.UTF_8)))
                return new Exchange(
                        status, headers, null, success ? FailureKind.PROTOCOL : null, false, true);
            JsonNode document = null;
            try {
                document = JSON.readTree(content);
            } catch (IOException malformed) {
                // Keep the status even if the provider returned a non-JSON body.
            }
            if (document != null && session.containsSecret(document))
                return new Exchange(
                        status, headers, null, success ? FailureKind.PROTOCOL : null, false, true);
            return new Exchange(
                    status,
                    headers,
                    document,
                    success && document == null ? FailureKind.PROTOCOL : null,
                    false,
                    false);
        } catch (BodyTooLargeException oversized) {
            return new Exchange(
                    status,
                    headers,
                    null,
                    success ? FailureKind.RESPONSE_TOO_LARGE : null,
                    false,
                    true);
        } catch (IOException failed) {
            return Exchange.interrupted(status, headers, false);
        }
    }

    static QueryDefinition queryDefinition(String operation) {
        try {
            QueryDefinition definition =
                    JSON.treeToValue(DEFINITIONS.required(operation), QueryDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Freshdesk query definition", invalid);
        }
    }

    static MutationDefinition mutationDefinition(String operation) {
        try {
            MutationDefinition definition =
                    JSON.treeToValue(DEFINITIONS.required(operation), MutationDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Freshdesk mutation definition", invalid);
        }
    }

    static Receipt receipt(Call call, long id, Exchange exchange, Session session) {
        String requestId = exchange.headers.first("X-Request-Id");
        if (requestId == null
                || !REQUEST_ID.matcher(requestId).matches()
                || session.containsSecret(requestId)) requestId = "";
        String objectId = id <= 0 ? "" : Long.toString(id);
        return new Receipt(
                call.getId(),
                PROVIDER,
                Rfc3339NanoTimestamp.fromInstant(Instant.now()),
                call.getIdempotencyKey(),
                session.containsSecret(objectId) ? "" : objectId,
                requestId,
                null);
    }

    static Failure failure(String operation, FailureKind kind, String message) {
        return new Failure(kind, PROVIDER, operation, message);
    }

    static final class Session {
        private final String key;
        private final String encoded;
        final long deadline = System.nanoTime() + Duration.ofSeconds(29).toNanos();

        Session(String key) {
            this.key = key;
            encoded =
                    Base64.getEncoder()
                            .encodeToString((key + ":X").getBytes(StandardCharsets.UTF_8));
        }

        boolean containsSecret(String value) {
            return value.contains(key) || value.contains(encoded);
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
        final boolean notSent;
        final boolean incomplete;

        Exchange(
                int status,
                ProviderHttpHeaders headers,
                JsonNode body,
                FailureKind readError,
                boolean notSent,
                boolean incomplete) {
            this.status = status;
            this.headers = headers == null ? ProviderHttpHeaders.EMPTY : headers;
            this.body = body;
            this.readError = readError;
            this.notSent = notSent;
            this.incomplete = incomplete;
        }

        static Exchange interrupted(int status, ProviderHttpHeaders headers, boolean notSent) {
            return new Exchange(status, headers, null, FailureKind.TRANSPORT, notSent, true);
        }

        boolean accepted() {
            return status >= 200 && status < 300;
        }

        boolean successful() {
            return accepted() && readError == null;
        }

        boolean definitelyRefused() {
            if (incomplete) return false;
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

        boolean canRetryUnsent() {
            return (notSent && readError != FailureKind.LOCAL_DEFECT)
                    || kind() == FailureKind.RATE_LIMIT
                    || (status == 503 && kind() == FailureKind.AVAILABILITY);
        }

        boolean shouldRetry() {
            FailureKind kind = kind();
            return kind == FailureKind.TRANSPORT
                    || kind == FailureKind.RATE_LIMIT
                    || kind == FailureKind.AVAILABILITY;
        }

        boolean hasNextPage() {
            return headers.all("Link").stream().anyMatch(value -> value.contains("rel=\"next\""));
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
                    readError == null
                            ? "Freshdesk returned HTTP " + status
                            : "Freshdesk exchange failed";
            return FreshdeskClient.failure(operation, kind(), message);
        }

        Duration retryDelay() {
            return readError == null
                    ? ProviderHttp.parseRetryAfter(headers.first("Retry-After"), Instant.now())
                    : Duration.ZERO;
        }
    }

    private static String providerEndpoint(String domain) {
        if (domain == null || !DOMAIN.matcher(domain).matches())
            throw new IllegalArgumentException(
                    "Freshdesk domain must be a lowercase helpdesk subdomain");
        return "https://" + domain + ".freshdesk.com/api/v2";
    }

    private static String validateEndpoint(String value) {
        String endpoint = ProviderHttp.validateBaseUrl(value);
        URI url = URI.create(endpoint);
        String host = url.getHost();
        boolean loopback =
                "localhost".equalsIgnoreCase(host)
                        || "127.0.0.1".equals(host)
                        || "[::1]".equals(host);
        boolean provider =
                host != null
                        && host.endsWith(".freshdesk.com")
                        && "https".equals(url.getScheme())
                        && DOMAIN.matcher(
                                        host.substring(
                                                0, host.length() - ".freshdesk.com".length()))
                                .matches();
        if ((!loopback && !provider) || endpoint.indexOf('\\') >= 0)
            throw new IllegalArgumentException("Invalid Freshdesk API endpoint");
        return endpoint;
    }

    private static long optionalNumber(JsonNode value) {
        if (value.isMissingNode()
                || value.isNull()
                || (value.isTextual() && value.asText().isEmpty())) return 0;
        if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
            throw new IllegalArgumentException("Invalid numeric Freshdesk connection setting");
        return value.longValue();
    }

    private static JsonNode definitionsResource() {
        try (InputStream stream =
                FreshdeskClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/freshworks/freshdesk/operation-definitions.json")) {
            if (stream == null) throw new IllegalStateException("Missing Freshdesk definitions");
            return JSON.readTree(stream);
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Freshdesk definitions", invalid);
        }
    }
}
