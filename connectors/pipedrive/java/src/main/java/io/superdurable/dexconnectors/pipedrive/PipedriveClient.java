// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
import java.util.function.*;

/** Bind Pipedrive records to a personal API token or a renewable company OAuth connection. */
public final class PipedriveClient {
    static final String PROVIDER = "pipedrive";
    private static final String DEFAULT_ENDPOINT = "https://api.pipedrive.com";
    private static final Duration REQUEST_TIMEOUT = Duration.ofSeconds(20);
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS);
    private static final JsonNode DEFINITIONS = resource("operation-definitions.json");
    private static final JsonNode AUTHORIZATION = resource("refresh-authorization.json");
    static final CRMObject EMPTY_RECORD =
            new CRMObject(
                    "", "", null, null, null, null, null, null, null, null, null, null, false, null,
                    null);
    private static final ObjectPage EMPTY_PAGE = new ObjectPage("", null, "");
    private final String endpoint;
    private final long maximumBytes;
    private final CredentialProvider<PipedriveCredentials> credentials;
    private final ManifestCredentialRefreshDriver<PipedriveCredentials> refresh;
    private final ProviderHttpTransport publicHttp;
    private final ProviderHttpTransport loopbackHttp;

    /**
     * Construct a redirect-safe client; a blank endpoint or zero response bound uses manifest
     * defaults.
     */
    public PipedriveClient(
            String endpoint,
            long maximumBytes,
            CredentialProvider<PipedriveCredentials> credentials) {
        this(
                endpoint,
                maximumBytes,
                credentials,
                new ProviderHttpClient(REQUEST_TIMEOUT, AddressPolicy.PUBLIC_HTTPS),
                new ProviderHttpClient(REQUEST_TIMEOUT, AddressPolicy.LOOPBACK_ONLY));
    }

    PipedriveClient(
            String endpoint,
            long maximumBytes,
            CredentialProvider<PipedriveCredentials> credentials,
            ProviderHttpTransport publicHttp,
            ProviderHttpTransport loopbackHttp) {
        this.endpoint =
                validatedEndpoint(
                        endpoint == null || endpoint.isEmpty() ? DEFAULT_ENDPOINT : endpoint);
        if (maximumBytes < 0)
            throw new IllegalArgumentException("Invalid Pipedrive response limit");
        this.maximumBytes = maximumBytes == 0 ? 1L << 20 : maximumBytes;
        this.credentials = Objects.requireNonNull(credentials);
        this.publicHttp = Objects.requireNonNull(publicHttp);
        this.loopbackHttp = Objects.requireNonNull(loopbackHttp);
        this.refresh =
                new ManifestCredentialRefreshDriver<>(
                        "Pipedrive", AUTHORIZATION, PipedriveCredentials.FIELDS, publicHttp);
    }

    /**
     * Bind a named Pipedrive project connection, including private or shared renewable credentials.
     */
    public static PipedriveClient fromProject(LoadedProject project, String name) {
        ConnectionConfiguration selected = null;
        for (ConnectionConfiguration entry : project.getConfiguration().getConnections()) {
            if (!PROVIDER.equals(entry.getConnectorId()) || !name.equals(entry.getConnectionName()))
                continue;
            if (selected != null || !PROVIDER.equals(entry.getProvider()))
                throw new IllegalArgumentException("Invalid Pipedrive project connection");
            selected = entry;
        }
        if (selected == null)
            throw new IllegalArgumentException("Missing Pipedrive project connection");
        String endpoint = "";
        long limit = 0;
        Iterator<Map.Entry<String, JsonNode>> entries = selected.getConfiguration().fields();
        while (entries.hasNext()) {
            Map.Entry<String, JsonNode> setting = entries.next();
            JsonNode value = setting.getValue();
            if ("endpoint".equals(setting.getKey()) && value.isTextual())
                endpoint = value.textValue();
            else if ("maxResponseBytes".equals(setting.getKey())
                    && value.isIntegralNumber()
                    && value.canConvertToLong()) limit = value.longValue();
            else if (!"maxResponseBytes".equals(setting.getKey()) || !value.asText().isEmpty())
                throw new IllegalArgumentException("Invalid Pipedrive project setting");
        }
        return new PipedriveClient(
                endpoint, limit, PipedriveCredentials.fromProject(project, selected));
    }

    /** Bind lookup of one record, including its standard and custom field values. */
    public Query<GetObjectInput, CRMObject> getObject() {
        return new RecordQuery<>(
                "getObject", "found", EMPTY_RECORD, ReadRequest::get, PipedriveRecords::get);
    }

    /** Bind a bounded CRM search returning partial records and a continuation cursor. */
    public Query<SearchObjectsInput, ObjectPage> searchObjects() {
        return new RecordQuery<>(
                "searchObjects",
                "searched",
                EMPTY_PAGE,
                ReadRequest::search,
                PipedriveRecords::search);
    }

    /** Bind a filtered, bounded page of full CRM records. */
    public Query<ListObjectsInput, ObjectPage> listObjects() {
        return new RecordQuery<>(
                "listObjects", "listed", EMPTY_PAGE, ReadRequest::list, PipedriveRecords::list);
    }

    /** Bind the repeat-safe field update to this connection. */
    public Mutation<UpdateObjectInput, CRMObject> updateObject() {
        return new UpdateObjectOperation(this);
    }

    /** Bind the checkpointed record creation to this connection. */
    public Mutation<CreateObjectInput, CRMObject> createObject() {
        return new CreateObjectOperation(this);
    }

    /** Bind identity search, update, and checkpointed creation to this connection. */
    public Mutation<UpsertObjectInput, UpsertedObject> upsertObject() {
        return new UpsertObjectOperation(this);
    }

    static MutationDefinition mutationDefinition(String operation) {
        try {
            MutationDefinition definition =
                    JSON.treeToValue(DEFINITIONS.required(operation), MutationDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Pipedrive Mutation definition", invalid);
        }
    }

    private final class RecordQuery<I, O> implements Query<I, O> {
        private final String operation;
        private final String success;
        private final O empty;
        private final Function<I, String> path;
        private final BiFunction<I, JsonNode, O> decode;
        private final QueryDefinition definition;

        RecordQuery(
                String operation,
                String success,
                O empty,
                Function<I, String> path,
                BiFunction<I, JsonNode, O> decode) {
            this.operation = operation;
            this.success = success;
            this.empty = empty;
            this.path = path;
            this.decode = decode;
            try {
                definition =
                        JSON.treeToValue(DEFINITIONS.required(operation), QueryDefinition.class);
                definition.validate();
            } catch (IOException invalid) {
                throw new IllegalStateException("Invalid Pipedrive Query definition", invalid);
            }
        }

        @Override
        public QueryDefinition definition() {
            return definition;
        }

        @Override
        public QueryAttempt<O> invoke(Call call, I input) throws InterruptedException {
            String target;
            try {
                if (input == null) throw new IllegalArgumentException();
                target = path.apply(input);
            } catch (IllegalArgumentException invalid) {
                return branch(
                        "defect",
                        FailureKind.VALIDATION,
                        "Invalid Pipedrive query",
                        Receipt.empty());
            }
            Access access;
            try {
                access = startSession(call);
            } catch (SessionFailure failure) {
                return failure.retry
                        ? retry(failure.kind, failure.getMessage(), Duration.ZERO)
                        : branch(
                                failure.branch,
                                failure.kind,
                                failure.getMessage(),
                                Receipt.empty());
            }
            Exchange reply = exchangeWithRenewal(call, access, "GET", target, null);
            if (reply.shouldRetry())
                return retry(reply.kind(), reply.message(), reply.retryDelay());
            String id = input instanceof GetObjectInput ? ((GetObjectInput) input).objectId : "";
            Receipt receipt = receipt(call, id, reply, access);
            if (!reply.isSuccess()) {
                String branch =
                        reply.kind() == FailureKind.LOCAL_DEFECT
                                ? "defect"
                                : reply.status == 404 && "getObject".equals(operation)
                                        ? "notFound"
                                        : "providerRejected";
                return branch(branch, reply.kind(), reply.message(), receipt);
            }
            if (reply.readError == FailureKind.RESPONSE_TOO_LARGE)
                return branch(
                        "invalidResponse",
                        reply.readError,
                        "Pipedrive response exceeded its limit",
                        receipt);
            try {
                return QueryAttempt.branch(
                        success, decode.apply(input, reply.document(access)), receipt);
            } catch (IOException | IllegalArgumentException invalid) {
                return branch(
                        "invalidResponse",
                        FailureKind.PROTOCOL,
                        "Pipedrive returned invalid record data",
                        receipt);
            }
        }

        private QueryAttempt<O> branch(
                String branch, FailureKind kind, String message, Receipt receipt) {
            return QueryAttempt.branch(
                    branch, empty, receipt, new Failure(kind, PROVIDER, operation, message));
        }

        private QueryAttempt<O> retry(FailureKind kind, String message, Duration delay) {
            return QueryAttempt.retry(new Failure(kind, PROVIDER, operation, message), delay);
        }
    }

    Access startSession(Call call) throws SessionFailure, InterruptedException {
        long deadline = System.nanoTime() + Duration.ofSeconds(25).toNanos();
        try {
            return new Access(Credentials.resolveCredential(credentials, call, refresh), deadline);
        } catch (ReauthorizationRequiredException terminal) {
            throw new SessionFailure(
                    "providerRejected",
                    FailureKind.AUTHENTICATION,
                    "Pipedrive authorization must be renewed");
        } catch (ObjectNotFoundException
                | ConnectionNotSelectedException
                | CredentialBrokerRejectedException
                | IllegalArgumentException invalid) {
            throw new SessionFailure(
                    "defect",
                    FailureKind.AUTHENTICATION,
                    "Pipedrive connection credentials are unavailable");
        } catch (IOException | RetryException unavailable) {
            throw new SessionFailure(
                    "", FailureKind.AVAILABILITY, "Pipedrive credential resolution failed");
        }
    }

    final class Access {
        final PipedriveCredentials initialKeys;
        final long deadline;
        private PipedriveCredentials keys;
        private String providerEndpoint;

        private Access(PipedriveCredentials keys, long deadline) {
            apply(keys);
            this.initialKeys = keys;
            this.deadline = deadline;
        }

        private void apply(PipedriveCredentials replacement) {
            if (replacement == null || !ProviderHttp.isHeaderSafeCredential(replacement.token()))
                throw new IllegalArgumentException("Invalid Pipedrive credential");
            String destination =
                    replacement.isOAuth() ? validatedEndpoint(replacement.apiDomain()) : endpoint;
            this.keys = replacement;
            this.providerEndpoint = destination;
        }

        boolean containsSecret(String text) {
            return keys.containsSecret(text) || initialKeys.containsSecret(text);
        }
    }

    boolean renew(Call call, Access access) throws InterruptedException {
        if (!access.keys.isOAuth() || access.deadline - System.nanoTime() <= 0) return false;
        try {
            PipedriveCredentials replacement =
                    Credentials.resolveCredentialAfterRejection(credentials, call, refresh);
            if (replacement != null
                    && replacement.isOAuth()
                    && !access.keys.token().equals(replacement.token())) {
                access.apply(replacement);
                return true;
            }
        } catch (IOException
                | RetryException
                | ReauthorizationRequiredException
                | RejectedCredentialNotRefreshedException
                | CredentialBrokerRejectedException
                | ConnectionNotSelectedException
                | IllegalArgumentException unavailable) {
            // Keep the provider's 401 when renewal does not produce a replacement.
        }
        return false;
    }

    Exchange exchangeWithRenewal(
            Call call, Access access, String method, String target, byte[] body)
            throws InterruptedException {
        Exchange reply = exchange(access, method, target, body, Long.MAX_VALUE);
        if (reply.status == 401 && renew(call, access))
            return exchange(access, method, target, body, Long.MAX_VALUE);
        return reply;
    }

    Exchange exchange(Access access, String method, String target, byte[] body, long writeDeadline)
            throws InterruptedException {
        long remaining = Math.min(access.deadline, writeDeadline) - System.nanoTime();
        if (remaining <= 0) return Exchange.failed(0, null, true);
        ProviderHttpResponse response;
        try {
            ProviderHttpRequest.Builder request =
                    ProviderHttpRequest.newBuilder(method, access.providerEndpoint + target)
                            .header("Accept", "application/json")
                            .timeout(
                                    Duration.ofNanos(
                                            Math.min(remaining, REQUEST_TIMEOUT.toNanos())));
            if (access.keys.isOAuth())
                request.header("Authorization", "Bearer " + access.keys.token());
            else request.header("X-Api-Token", access.keys.token());
            if (body != null) request.header("Content-Type", "application/json").body(body);
            ProviderHttpTransport transport =
                    isLoopback(URI.create(access.providerEndpoint).getHost())
                            ? loopbackHttp
                            : publicHttp;
            response = transport.send(request.build());
        } catch (AddressRefusalException refused) {
            return Exchange.failed(0, null, true);
        } catch (ProviderTransportException unavailable) {
            Integer status = unavailable.getStatusCode();
            return Exchange.failed(
                    status == null ? 0 : status,
                    unavailable.getHeaders(),
                    unavailable.isProvablyNotSent());
        } catch (IOException unavailable) {
            return Exchange.failed(0, null, false);
        } catch (IllegalArgumentException invalid) {
            return new Exchange(0, ProviderHttpHeaders.EMPTY, null, FailureKind.LOCAL_DEFECT, true);
        }
        int status = response.getStatusCode();
        ProviderHttpHeaders headers = response.getHeaders();
        try {
            byte[] content =
                    response.readBoundedBody(status >= 200 && status < 300 ? maximumBytes : 65536);
            return new Exchange(status, headers, content, null, false);
        } catch (BodyTooLargeException oversized) {
            return new Exchange(status, headers, null, FailureKind.RESPONSE_TOO_LARGE, false);
        } catch (IOException interrupted) {
            return Exchange.failed(status, headers, false);
        }
    }

    static final class SessionFailure extends Exception {
        private static final long serialVersionUID = 1L;
        final String branch;
        final boolean retry;
        final FailureKind kind;

        SessionFailure(String branch, FailureKind kind, String message) {
            super(message);
            this.branch = branch;
            this.retry = branch.isEmpty();
            this.kind = kind;
        }
    }

    static final class Exchange {
        final int status;
        final ProviderHttpHeaders headers;
        final byte[] body;
        final FailureKind readError;
        final boolean wasNotSent;

        Exchange(
                int status,
                ProviderHttpHeaders headers,
                byte[] body,
                FailureKind readError,
                boolean wasNotSent) {
            this.status = status;
            this.headers = headers == null ? ProviderHttpHeaders.EMPTY : headers;
            this.body = body;
            this.readError = readError;
            this.wasNotSent = wasNotSent;
        }

        static Exchange failed(int status, ProviderHttpHeaders headers, boolean wasNotSent) {
            return new Exchange(status, headers, null, FailureKind.TRANSPORT, wasNotSent);
        }

        Exchange invalidRecord() {
            return new Exchange(status, headers, null, FailureKind.PROTOCOL, false);
        }

        boolean isSuccess() {
            return status >= 200 && status < 300;
        }

        boolean isDefiniteRefusal() {
            if (readError == FailureKind.TRANSPORT || readError == FailureKind.LOCAL_DEFECT)
                return false;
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
                    return status == 429
                            && dailyBudgetExhausted(
                                    headers.first("x-daily-ratelimit-token-remaining"));
            }
        }

        boolean shouldRetry() {
            FailureKind kind = kind();
            return kind == FailureKind.TRANSPORT
                    || kind == FailureKind.RATE_LIMIT
                    || kind == FailureKind.AVAILABILITY;
        }

        FailureKind kind() {
            if (readError != null && (readError != FailureKind.RESPONSE_TOO_LARGE || isSuccess()))
                return readError;
            if (status == 429)
                return dailyBudgetExhausted(headers.first("x-daily-ratelimit-token-remaining"))
                        ? FailureKind.QUOTA_EXHAUSTED
                        : FailureKind.RATE_LIMIT;
            if (status == 408 || status == 409 || (status >= 500 && status != 501))
                return FailureKind.AVAILABILITY;
            switch (status) {
                case 401:
                    return FailureKind.AUTHENTICATION;
                case 403:
                    return FailureKind.AUTHORIZATION;
                case 404:
                    return FailureKind.NOT_FOUND;
                case 400:
                case 422:
                    return FailureKind.VALIDATION;
                default:
                    return status >= 300 && status < 400
                            ? FailureKind.PROTOCOL
                            : FailureKind.PROVIDER_REJECTION;
            }
        }

        String message() {
            if (readError == FailureKind.TRANSPORT)
                return wasNotSent
                        ? "Pipedrive request did not leave the process"
                        : "Pipedrive response was interrupted";
            if (readError == FailureKind.LOCAL_DEFECT)
                return "Pipedrive request could not be built";
            if (kind() == FailureKind.RESPONSE_TOO_LARGE)
                return "Pipedrive response exceeded its limit";
            if (readError == FailureKind.PROTOCOL) return "Pipedrive returned invalid record data";
            if (kind() == FailureKind.QUOTA_EXHAUSTED)
                return "Pipedrive daily API budget is exhausted";
            return "Pipedrive returned HTTP " + status;
        }

        Duration retryDelay() {
            if (readError == FailureKind.TRANSPORT) return Duration.ZERO;
            Duration delay =
                    ProviderHttp.parseRetryAfter(headers.first("Retry-After"), Instant.now());
            if (kind() != FailureKind.RATE_LIMIT) return delay;
            Duration burst = burstDelay(headers.first("x-ratelimit-reset"));
            return delay.compareTo(burst) < 0 ? burst : delay;
        }

        JsonNode document(Access access) throws IOException {
            if (body == null || access.containsSecret(new String(body, StandardCharsets.UTF_8)))
                throw new IllegalArgumentException("Invalid Pipedrive response");
            JsonNode document = JSON.readTree(body);
            if (document == null || containsSecret(document, access))
                throw new IllegalArgumentException("Invalid Pipedrive response");
            return document;
        }
    }

    static Receipt receipt(Call call, String id, Exchange reply, Access access) {
        String correlation = reply == null ? null : reply.headers.first("x-correlation-id");
        if (correlation == null
                || !correlation.matches("[A-Za-z0-9-]{1,64}")
                || (access != null && access.containsSecret(correlation))) correlation = "";
        String safeId = access != null && access.containsSecret(id) ? "" : id;
        return new Receipt(
                call.getId(),
                PROVIDER,
                Rfc3339NanoTimestamp.fromInstant(Instant.now()),
                call.getIdempotencyKey(),
                safeId,
                correlation,
                null);
    }

    private static boolean containsSecret(JsonNode document, Access access) {
        if (document.isTextual()) return access.containsSecret(document.textValue());
        Iterator<String> names = document.fieldNames();
        while (names.hasNext()) if (access.containsSecret(names.next())) return true;
        for (JsonNode child : document) if (containsSecret(child, access)) return true;
        return false;
    }

    private static boolean dailyBudgetExhausted(String raw) {
        if (raw == null) return false;
        try {
            return Long.parseLong(raw.trim()) <= 0;
        } catch (NumberFormatException invalid) {
            return false;
        }
    }

    private static Duration burstDelay(String raw) {
        if (raw != null) {
            try {
                double seconds = Double.parseDouble(raw.trim());
                if (Double.isFinite(seconds))
                    return Duration.ofNanos(
                            (long) (Math.max(2, Math.min(seconds, 10)) * 1_000_000_000L));
            } catch (NumberFormatException invalid) {
                // Use the provider's standard burst window.
            }
        }
        return Duration.ofSeconds(2);
    }

    private static String validatedEndpoint(String value) {
        String base = ProviderHttp.validateBaseUrl(value);
        URI address = URI.create(base);
        String host = address.getHost().toLowerCase(Locale.ROOT);
        if (!address.getPath().isEmpty()
                || !(isLoopback(host)
                        || ("https".equals(address.getScheme())
                                && (host.equals("pipedrive.com")
                                        || host.endsWith(".pipedrive.com")))))
            throw new IllegalArgumentException(
                    "Pipedrive API endpoint must be a company or loopback origin");
        return base;
    }

    private static boolean isLoopback(String host) {
        return "localhost".equalsIgnoreCase(host)
                || "[::1]".equals(host)
                || "::1".equals(host)
                || host.matches("127(?:\\.[0-9]{1,3}){3}");
    }

    private static JsonNode resource(String name) {
        try (InputStream input =
                PipedriveClient.class.getResourceAsStream(
                        "/META-INF/dex-connectors/pipedrive/" + name)) {
            return JSON.readTree(Objects.requireNonNull(input));
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Pipedrive manifest resource", invalid);
        }
    }
}
