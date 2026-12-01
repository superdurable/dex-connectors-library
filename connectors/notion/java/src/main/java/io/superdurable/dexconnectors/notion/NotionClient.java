// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CredentialProvider;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.QueryDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionConfiguration;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionKey;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.projectconfig.ProjectCredentialProvider;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressPolicy;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressRefusalException;
import io.superdurable.dexconnectors.sdk.providerhttp.BodyTooLargeException;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpClient;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpHeaders;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpRequest;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderTransportException;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayDeque;
import java.util.Collections;
import java.util.Deque;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.function.Supplier;

/** Access a named Notion connection, resolving its API token on each call. */
public final class NotionClient {
    static final String ID = "notion";
    static final ObjectMapper JSON = new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    static final Duration READ_TIMEOUT = Duration.ofSeconds(20);
    private static final long READ_DEADLINE_NANOS = Duration.ofSeconds(25).toNanos();
    private static final String API_VERSION = "2026-03-11";
    private static final JsonNode DEFINITIONS = definitions();

    final NotionConfig config;
    private final CredentialProvider<SecretString> credentials;
    private final ProviderHttpTransport http;
    private final Supplier<Instant> now;

    /** Bind provider settings, token supplier, HTTP transport and the clock used for retry hints. */
    public NotionClient(NotionConfig config, CredentialProvider<SecretString> credentials,
            ProviderHttpTransport http, Supplier<Instant> now) {
        this.config = Objects.requireNonNull(config);
        this.credentials = Objects.requireNonNull(credentials);
        this.http = Objects.requireNonNull(http);
        this.now = Objects.requireNonNull(now);
    }

    /** Load a named local or hosted Notion connection and its credential resolver. */
    public static NotionClient fromProject(LoadedProject project, String name) {
        ConnectionConfiguration connection = project.getConfiguration().getConnections().stream()
                .filter(candidate -> ID.equals(candidate.getConnectorId()) && name.equals(candidate.getConnectionName()))
                .findFirst().orElseThrow(() -> new IllegalArgumentException("Notion connection is missing"));
        if (!ID.equals(connection.getProvider())) throw new IllegalArgumentException("Notion connection provider differs");
        NotionConfig config = new NotionConfig(connection.getConfiguration());
        CredentialProvider<SecretString> credentials = new ProjectCredentialProvider<>(
                project.getConnections(), new ConnectionKey(ID, name), fields -> {
                    JsonNode token = fields.get("api_token");
                    if (fields.size() != 1 || token == null || !token.isTextual())
                        throw new IllegalArgumentException("Notion API token is missing");
                    return new SecretString(token.textValue());
                });
        AddressPolicy policy = config.endpoint.startsWith("http://") ? AddressPolicy.LOOPBACK_ONLY : AddressPolicy.PUBLIC_HTTPS;
        return new NotionClient(config, credentials, new ProviderHttpClient(Duration.ofSeconds(60), policy), Instant::now);
    }

    /** Bind the Search Query. One call reads at most one page of titles. */
    public Query<SearchInput, SearchOutput> search() {
        return new SearchOperation(this);
    }

    /** Bind the Query that reads one bounded page of data source rows. */
    public Query<QueryDatabaseInput, QueryDatabaseOutput> queryDatabase() {
        return new QueryDatabaseOperation(this);
    }

    /** Bind the Query that reads page metadata and bounded top-level blocks. */
    public Query<GetPageInput, GetPageOutput> getPage() {
        return new GetPageOperation(this);
    }

    Session openRead(Call call) throws RequestFailure, InterruptedException {
        SecretString secret;
        try {
            secret = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            throw RequestFailure.terminal("defect", FailureKind.AUTHENTICATION, Receipt.empty());
        }
        if (secret == null || !ProviderHttp.isHeaderSafeCredential(secret.reveal()))
            throw RequestFailure.terminal("defect", FailureKind.AUTHENTICATION, Receipt.empty());
        return new Session(secret.reveal(), System.nanoTime() + READ_DEADLINE_NANOS);
    }

    final class Session {
        private final String token;
        private final long deadlineNanos;

        Session(String token, long deadlineNanos) {
            this.token = token;
            this.deadlineNanos = deadlineNanos;
        }

        Response read(String method, String path, Map<String, List<String>> parameters, JsonNode payload, String objectId)
                throws RequestFailure {
            Response response;
            try {
                response = send(method, path, parameters, payload);
            } catch (IOException | AddressRefusalException unavailable) {
                throw RequestFailure.retry(FailureKind.TRANSPORT, Duration.ZERO);
            }
            classifyRead(response, objectId);
            return response;
        }

        private Response send(String method, String path, Map<String, List<String>> parameters, JsonNode payload)
                throws IOException, RequestFailure {
            long remaining = deadlineNanos - System.nanoTime();
            if (remaining <= 0) throw RequestFailure.retry(FailureKind.TRANSPORT, Duration.ZERO);
            String query = ProviderHttp.encodeQueryValues(parameters);
            String target = config.endpoint + "/v1" + path + (query.isEmpty() ? "" : "?" + query);
            ProviderHttpRequest.Builder request = ProviderHttpRequest.newBuilder(method, target)
                    .header("Authorization", "Bearer " + token)
                    .header("Notion-Version", API_VERSION)
                    .header("Accept", "application/json")
                    .timeout(Duration.ofNanos(Math.min(remaining, READ_TIMEOUT.toNanos())));
            if (payload != null) {
                try {
                    request.header("Content-Type", "application/json").body(JSON.writeValueAsBytes(payload));
                } catch (IOException invalid) {
                    throw RequestFailure.terminal("defect", FailureKind.LOCAL_DEFECT, Receipt.empty());
                }
            }
            try (ProviderHttpResponse response = http.send(request.build())) {
                int status = response.getStatusCode();
                ProviderHttpHeaders headers = response.getHeaders();
                byte[] body;
                try {
                    body = response.readBoundedBody(isSuccess(status) ? config.maxResponseBytes : ProviderHttp.MAX_ERROR_BODY_BYTES);
                } catch (BodyTooLargeException large) {
                    return new Response(status, headers, null, FailureKind.RESPONSE_TOO_LARGE, token);
                } catch (IOException interrupted) {
                    return new Response(status, headers, null, FailureKind.TRANSPORT, token);
                }
                if (bodyReflectsToken(body, token))
                    return new Response(status, headers, null, FailureKind.PROTOCOL, token);
                return new Response(status, headers, body, null, token);
            } catch (ProviderTransportException interrupted) {
                if (interrupted.getStatusCode() == null) throw interrupted;
                return new Response(interrupted.getStatusCode(), interrupted.getHeaders(), null, FailureKind.TRANSPORT, token);
            }
        }
    }

    static QueryDefinition queryDefinition(String operation) {
        try {
            QueryDefinition definition = JSON.treeToValue(DEFINITIONS.required(operation), QueryDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Notion Query definition", invalid);
        }
    }

    private void classifyRead(Response response, String objectId) throws RequestFailure {
        int status = response.status;
        Receipt receipt = response.receipt(objectId);
        if (status == 429 && "public_api_request_blocked".equals(response.errorToken("/additional_data/rate_limit_reason")))
            throw RequestFailure.terminal("providerRejected", FailureKind.PROVIDER_REJECTION, receipt);
        Duration delay = ProviderHttp.parseRetryAfter(response.headers.first("Retry-After"), now.get());
        if (status == 429 || status == 529) throw RequestFailure.retry(FailureKind.RATE_LIMIT, delay);
        if (status == 409) throw RequestFailure.retry(FailureKind.CONFLICT, delay);
        if (status == 408 || status >= 500) throw RequestFailure.retry(FailureKind.AVAILABILITY, delay);
        if (status == 404) throw RequestFailure.terminal("notFound", FailureKind.NOT_FOUND, receipt);
        if (status >= 400 && status < 500) {
            FailureKind kind = status == 400 ? FailureKind.VALIDATION : status == 401 ? FailureKind.AUTHENTICATION
                    : status == 403 ? FailureKind.AUTHORIZATION : FailureKind.PROVIDER_REJECTION;
            throw RequestFailure.terminal("providerRejected", kind, receipt);
        }
        if (!isSuccess(status)) throw RequestFailure.malformed(receipt);
        if (response.bodyFailure == FailureKind.TRANSPORT) throw RequestFailure.retry(FailureKind.TRANSPORT, Duration.ZERO);
        if (response.bodyFailure != null) throw RequestFailure.terminal("invalidResponse", response.bodyFailure, receipt);
    }

    private static boolean isSuccess(int status) {
        return status >= 200 && status < 300;
    }

    private static boolean bodyReflectsToken(byte[] body, String token) {
        String decoded = new String(body, StandardCharsets.UTF_8);
        if (decoded.contains(token)) return true;
        if (decoded.indexOf('\\') < 0) return false;
        JsonNode json;
        try {
            json = JSON.readTree(body);
        } catch (IOException invalid) {
            return false;
        }
        if (json == null) return false;
        Deque<JsonNode> pending = new ArrayDeque<>();
        pending.add(json);
        while (!pending.isEmpty()) {
            JsonNode node = pending.removeLast();
            if (node.isTextual() && node.textValue().contains(token)) return true;
            if (node.isObject()) {
                Iterator<String> names = node.fieldNames();
                while (names.hasNext()) if (names.next().contains(token)) return true;
            }
            node.elements().forEachRemaining(pending::add);
        }
        return false;
    }

    private static JsonNode definitions() {
        try (InputStream input = NotionClient.class.getResourceAsStream(
                "/META-INF/dex-connectors/notion/operation-definitions.json")) {
            return JSON.readTree(Objects.requireNonNull(input));
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Notion package metadata", invalid);
        }
    }

    static final class Response {
        final int status;
        final ProviderHttpHeaders headers;
        final byte[] body;
        final FailureKind bodyFailure;
        private final String requestId;

        Response(int status, ProviderHttpHeaders headers, byte[] body, FailureKind bodyFailure, String token) {
            this.status = status;
            this.headers = headers == null ? ProviderHttpHeaders.EMPTY : headers;
            this.body = body == null ? new byte[0] : body;
            this.bodyFailure = bodyFailure;
            String candidate = this.headers.first("X-Notion-Request-Id");
            if (candidate == null || !candidate.matches("[!-~]{1,128}")) candidate = errorToken("/request_id");
            this.requestId = candidate.contains(token) ? "" : candidate;
        }

        Receipt receipt(String objectId) {
            return Receipt.newBuilder().providerRequestId(requestId).providerObjectId(objectId).build();
        }

        String errorToken(String pointer) {
            List<String> values = ProviderHttp.readErrorTokens(body, Collections.singletonList(pointer));
            return values.isEmpty() ? "" : values.get(0);
        }
    }

    static final class RequestFailure extends Exception {
        private static final long serialVersionUID = 1L;
        final String branch;
        final FailureKind kind;
        final Receipt receipt;
        final Duration delay;

        private final String message;

        private RequestFailure(String branch, FailureKind kind, Receipt receipt, Duration delay) {
            this(branch, kind, receipt, delay, "Notion read could not be completed");
        }

        private RequestFailure(String branch, FailureKind kind, Receipt receipt, Duration delay, String message) {
            this.branch = branch;
            this.kind = kind;
            this.receipt = receipt;
            this.delay = delay;
            this.message = message;
        }

        <O> QueryAttempt<O> query(String operation, String terminalBranch, O empty) {
            Failure failure = new Failure(kind, ID, operation, message);
            return branch.isEmpty() ? QueryAttempt.retry(failure, delay)
                    : QueryAttempt.branch(terminalBranch, empty, receipt, failure);
        }

        RequestFailure withReceipt(Receipt replacement) {
            return branch.isEmpty() ? this : new RequestFailure(branch, kind, replacement, delay, message);
        }

        RequestFailure withMessage(String safeMessage) {
            return new RequestFailure(branch, kind, receipt, delay, safeMessage);
        }

        static RequestFailure invalidInput() {
            return terminal("defect", FailureKind.VALIDATION, Receipt.empty());
        }

        static RequestFailure malformed(Receipt receipt) {
            return terminal("invalidResponse", FailureKind.PROTOCOL, receipt);
        }

        static RequestFailure terminal(String branch, FailureKind kind, Receipt receipt) {
            return new RequestFailure(branch, kind, receipt, Duration.ZERO);
        }

        static RequestFailure retry(FailureKind kind, Duration delay) {
            return new RequestFailure("", kind, Receipt.empty(), delay);
        }
    }
}
