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
    private static final String PROVIDER = "pipedrive";
    private static final String DEFAULT_ENDPOINT = "https://api.pipedrive.com";
    private static final Duration REQUEST_TIMEOUT = Duration.ofSeconds(20);
    static final ObjectMapper JSON =
            new ObjectMapper()
                    .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
                    .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS);
    private static final JsonNode DEFINITIONS = resource("operation-definitions.json");
    private static final JsonNode AUTHORIZATION = resource("refresh-authorization.json");
    private static final CRMObject EMPTY_RECORD =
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
            long deadline = System.nanoTime() + Duration.ofSeconds(25).toNanos();
            Access access;
            try {
                access = new Access(Credentials.resolveCredential(credentials, call, refresh));
            } catch (ReauthorizationRequiredException terminal) {
                return branch(
                        "providerRejected",
                        FailureKind.AUTHENTICATION,
                        "Pipedrive authorization must be renewed",
                        Receipt.empty());
            } catch (ObjectNotFoundException
                    | ConnectionNotSelectedException
                    | CredentialBrokerRejectedException
                    | IllegalArgumentException invalid) {
                return branch(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Pipedrive connection credentials are unavailable",
                        Receipt.empty());
            } catch (IOException | RetryException unavailable) {
                return retry(
                        FailureKind.AVAILABILITY,
                        "Pipedrive credential resolution failed",
                        Duration.ZERO);
            }
            try {
                Exchange reply = exchange(access, target, deadline);
                PipedriveCredentials initialKeys = access.keys;
                if (reply.status == 401 && access.keys.isOAuth() && deadline > System.nanoTime()) {
                    Access renewed = renew(call, initialKeys.token());
                    if (renewed != null) {
                        access = renewed;
                        reply = exchange(access, target, deadline);
                    }
                }
                Receipt receipt = receipt(call, input, reply, access.keys, initialKeys);
                if (reply.readError == FailureKind.TRANSPORT)
                    return retry(
                            FailureKind.TRANSPORT,
                            "Pipedrive response was interrupted",
                            Duration.ZERO);
                if (reply.status < 200 || reply.status >= 300) return rejected(reply, receipt);
                if (reply.readError == FailureKind.RESPONSE_TOO_LARGE)
                    return branch(
                            "invalidResponse",
                            reply.readError,
                            "Pipedrive response exceeded its limit",
                            receipt);
                try {
                    String raw = new String(reply.body, StandardCharsets.UTF_8);
                    if (access.keys.containsSecret(raw) || initialKeys.containsSecret(raw))
                        throw new IllegalArgumentException();
                    JsonNode document = JSON.readTree(reply.body);
                    if (document == null || containsSecret(document, access.keys, initialKeys))
                        throw new IllegalArgumentException();
                    return QueryAttempt.branch(success, decode.apply(input, document), receipt);
                } catch (IOException | IllegalArgumentException invalid) {
                    return branch(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "Pipedrive returned invalid record data",
                            receipt);
                }
            } catch (IOException | AddressRefusalException unavailable) {
                return retry(FailureKind.TRANSPORT, "Pipedrive request failed", Duration.ZERO);
            }
        }

        private QueryAttempt<O> rejected(Exchange reply, Receipt receipt) {
            int status = reply.status;
            String message = "Pipedrive returned HTTP " + status;
            Duration delay =
                    ProviderHttp.parseRetryAfter(reply.headers.first("Retry-After"), Instant.now());
            if (status == 429) {
                if (dailyBudgetExhausted(reply.headers.first("x-daily-ratelimit-token-remaining")))
                    return branch(
                            "providerRejected",
                            FailureKind.QUOTA_EXHAUSTED,
                            "Pipedrive daily API budget is exhausted",
                            receipt);
                Duration burst = burstDelay(reply.headers.first("x-ratelimit-reset"));
                return retry(
                        FailureKind.RATE_LIMIT,
                        message,
                        delay.compareTo(burst) < 0 ? burst : delay);
            }
            if (status == 408 || status == 409 || (status >= 500 && status != 501))
                return retry(FailureKind.AVAILABILITY, message, delay);
            if (status == 404 && "getObject".equals(operation))
                return branch("notFound", FailureKind.NOT_FOUND, message, receipt);
            FailureKind kind;
            switch (status) {
                case 401:
                    kind = FailureKind.AUTHENTICATION;
                    break;
                case 403:
                    kind = FailureKind.AUTHORIZATION;
                    break;
                case 404:
                    kind = FailureKind.NOT_FOUND;
                    break;
                case 400:
                case 422:
                    kind = FailureKind.VALIDATION;
                    break;
                default:
                    kind =
                            status >= 300 && status < 400
                                    ? FailureKind.PROTOCOL
                                    : FailureKind.PROVIDER_REJECTION;
            }
            return branch("providerRejected", kind, message, receipt);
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

    private final class Access {
        final PipedriveCredentials keys;
        final String providerEndpoint;

        Access(PipedriveCredentials keys) {
            if (keys == null || !ProviderHttp.isHeaderSafeCredential(keys.token()))
                throw new IllegalArgumentException("Invalid Pipedrive credential");
            this.keys = keys;
            this.providerEndpoint = keys.isOAuth() ? validatedEndpoint(keys.apiDomain()) : endpoint;
        }
    }

    private Access renew(Call call, String rejectedToken) throws InterruptedException {
        try {
            PipedriveCredentials replacement =
                    Credentials.resolveCredentialAfterRejection(credentials, call, refresh);
            if (replacement != null
                    && replacement.isOAuth()
                    && !rejectedToken.equals(replacement.token())) return new Access(replacement);
        } catch (IOException
                | RetryException
                | ReauthorizationRequiredException
                | RejectedCredentialNotRefreshedException
                | CredentialBrokerRejectedException
                | ConnectionNotSelectedException
                | IllegalArgumentException unavailable) {
            // Keep the provider's 401 when renewal does not produce a replacement.
        }
        return null;
    }

    private Exchange exchange(Access access, String target, long deadline)
            throws IOException, InterruptedException {
        long remaining = deadline - System.nanoTime();
        if (remaining <= 0) throw new ProviderTransportException(true, null, null);
        ProviderHttpRequest.Builder request =
                ProviderHttpRequest.newBuilder("GET", access.providerEndpoint + target)
                        .header("Accept", "application/json")
                        .timeout(Duration.ofNanos(Math.min(remaining, REQUEST_TIMEOUT.toNanos())));
        if (access.keys.isOAuth()) request.header("Authorization", "Bearer " + access.keys.token());
        else request.header("X-Api-Token", access.keys.token());
        ProviderHttpTransport transport =
                isLoopback(URI.create(access.providerEndpoint).getHost())
                        ? loopbackHttp
                        : publicHttp;
        ProviderHttpResponse response = transport.send(request.build());
        int status = response.getStatusCode();
        ProviderHttpHeaders headers = response.getHeaders();
        try {
            byte[] body =
                    response.readBoundedBody(status >= 200 && status < 300 ? maximumBytes : 65536);
            return new Exchange(status, headers, body, null);
        } catch (BodyTooLargeException oversized) {
            return new Exchange(status, headers, null, FailureKind.RESPONSE_TOO_LARGE);
        } catch (IOException interrupted) {
            return new Exchange(status, headers, null, FailureKind.TRANSPORT);
        }
    }

    private static final class Exchange {
        final int status;
        final ProviderHttpHeaders headers;
        final byte[] body;
        final FailureKind readError;

        Exchange(int status, ProviderHttpHeaders headers, byte[] body, FailureKind readError) {
            this.status = status;
            this.headers = headers;
            this.body = body;
            this.readError = readError;
        }
    }

    private static Receipt receipt(
            Call call,
            Object input,
            Exchange reply,
            PipedriveCredentials keys,
            PipedriveCredentials initialKeys) {
        String id = input instanceof GetObjectInput ? ((GetObjectInput) input).objectId : "";
        String correlation = reply.headers.first("x-correlation-id");
        if (correlation == null
                || !correlation.matches("[A-Za-z0-9-]{1,64}")
                || keys.containsSecret(correlation)
                || initialKeys.containsSecret(correlation)) correlation = "";
        return new Receipt(
                call.getId(),
                PROVIDER,
                Rfc3339NanoTimestamp.fromInstant(Instant.now()),
                call.getIdempotencyKey(),
                id,
                correlation,
                null);
    }

    private static boolean containsSecret(
            JsonNode document, PipedriveCredentials keys, PipedriveCredentials initialKeys) {
        if (document.isTextual())
            return keys.containsSecret(document.textValue())
                    || initialKeys.containsSecret(document.textValue());
        if (document.isObject()) {
            Iterator<String> names = document.fieldNames();
            while (names.hasNext()) {
                String name = names.next();
                if (keys.containsSecret(name) || initialKeys.containsSecret(name)) return true;
            }
        }
        for (JsonNode child : document) if (containsSecret(child, keys, initialKeys)) return true;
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
