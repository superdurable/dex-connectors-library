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
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.MutationDefinition;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.ReauthorizationRequiredException;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.QueryDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionConfiguration;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionKey;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionNotSelectedException;
import io.superdurable.dexconnectors.sdk.projectconfig.CredentialBrokerRejectedException;
import io.superdurable.dexconnectors.sdk.projectconfig.ObjectNotFoundException;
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
    static final Duration WRITE_TIMEOUT = Duration.ofSeconds(60);
    private static final long CREATE_DEADLINE_NANOS = Duration.ofSeconds(115).toNanos();
    private static final long WRITE_DEADLINE_NANOS = Duration.ofSeconds(85).toNanos();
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
        return new NotionClient(config, credentials, new ProviderHttpClient(WRITE_TIMEOUT, policy), Instant::now);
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

    /** Bind the Mutation that creates one row with a durable send cap. */
    public Mutation<CreatePageInput, CreatePageOutput> createPage() {
        return new CreatePageOperation(this);
    }

    /** Bind the Mutation that replaces absolute page property values. */
    public Mutation<UpdatePagePropertiesInput, UpdatePagePropertiesOutput> updatePageProperties() {
        return new UpdatePagePropertiesOperation(this);
    }

    Session openRead(Call call) throws RequestFailure, InterruptedException {
        return open(call, READ_DEADLINE_NANOS, false);
    }

    Session openWrite(Call call) throws RequestFailure, InterruptedException {
        return open(call, WRITE_DEADLINE_NANOS, true);
    }

    Session openCreate(Call call) throws RequestFailure, InterruptedException {
        return open(call, CREATE_DEADLINE_NANOS, true);
    }

    private Session open(Call call, long timeoutNanos, boolean retryCredentialFailure)
            throws RequestFailure, InterruptedException {
        SecretString secret;
        try {
            secret = credentials.resolve(call);
        } catch (IOException | RuntimeException unavailable) {
            if (retryCredentialFailure && !isTerminalCredentialFailure(unavailable))
                throw RequestFailure.retry(FailureKind.AUTHENTICATION, Duration.ZERO);
            throw RequestFailure.terminal("defect", FailureKind.AUTHENTICATION, Receipt.empty());
        }
        if (secret == null || !ProviderHttp.isHeaderSafeCredential(secret.reveal()))
            throw RequestFailure.terminal("defect", FailureKind.AUTHENTICATION, Receipt.empty());
        return new Session(secret.reveal(), System.nanoTime() + timeoutNanos);
    }

    private static boolean isTerminalCredentialFailure(Throwable problem) {
        for (int depth = 0; depth < 32 && problem != null; depth++, problem = problem.getCause()) {
            if (problem instanceof ReauthorizationRequiredException || problem instanceof ObjectNotFoundException
                    || problem instanceof ConnectionNotSelectedException || problem instanceof CredentialBrokerRejectedException
                    || problem instanceof IllegalArgumentException) return true;
        }
        return false;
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
                response = send(method, path, parameters, payload, READ_TIMEOUT);
            } catch (IOException | AddressRefusalException unavailable) {
                throw RequestFailure.retry(FailureKind.TRANSPORT, Duration.ZERO);
            }
            classifyRead(response, objectId);
            return response;
        }

        Response updateProperties(String pageId, JsonNode payload) throws RequestFailure {
            Response response;
            try {
                response = send("PATCH", "/pages/" + pageId, Collections.emptyMap(), payload, WRITE_TIMEOUT);
            } catch (IOException | AddressRefusalException unavailable) {
                throw RequestFailure.retry(FailureKind.TRANSPORT, Duration.ZERO);
            }
            classifyAbsoluteWrite(response, pageId);
            return response;
        }

        Response createPage(byte[] body, Instant writeDeadline) throws IOException {
            Duration timeLeft = Duration.between(Instant.now(), writeDeadline);
            if (timeLeft.isZero() || timeLeft.isNegative())
                throw new ProviderTransportException(true, null, null);
            return exchange("POST", "/pages", Collections.emptyMap(), body,
                    timeLeft.compareTo(WRITE_TIMEOUT) < 0 ? timeLeft : WRITE_TIMEOUT);
        }

        Response unreadable(int status) {
            return new Response(status, ProviderHttpHeaders.EMPTY, null, FailureKind.TRANSPORT, token);
        }

        private Response send(String method, String path, Map<String, List<String>> parameters, JsonNode payload,
                Duration requestTimeout) throws IOException, RequestFailure {
            byte[] body = payload == null ? null : encodePayload(payload);
            return exchange(method, path, parameters, body, requestTimeout);
        }

        private Response exchange(String method, String path, Map<String, List<String>> parameters, byte[] payload,
                Duration requestTimeout) throws IOException {
            long remaining = deadlineNanos - System.nanoTime();
            if (remaining <= 0) throw new ProviderTransportException(true, null, null);
            String query = ProviderHttp.encodeQueryValues(parameters);
            String target = config.endpoint + "/v1" + path + (query.isEmpty() ? "" : "?" + query);
            ProviderHttpRequest.Builder request = ProviderHttpRequest.newBuilder(method, target)
                    .header("Authorization", "Bearer " + token)
                    .header("Notion-Version", API_VERSION)
                    .header("Accept", "application/json")
                    .timeout(Duration.ofNanos(Math.min(remaining, requestTimeout.toNanos())));
            if (payload != null) request.header("Content-Type", "application/json").body(payload);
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

    static byte[] encodePayload(JsonNode payload) throws RequestFailure {
        try {
            return JSON.writeValueAsBytes(payload);
        } catch (IOException invalid) {
            throw RequestFailure.terminal("defect", FailureKind.LOCAL_DEFECT, Receipt.empty());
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

    static MutationDefinition mutationDefinition(String operation) {
        try {
            MutationDefinition definition = JSON.treeToValue(DEFINITIONS.required(operation), MutationDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Notion Mutation definition", invalid);
        }
    }

    private void classifyAbsoluteWrite(Response response, String objectId) throws RequestFailure {
        if (isSuccess(response.status)) {
            if (response.bodyFailure != null) throw RequestFailure.retry(response.bodyFailure, Duration.ZERO);
            return;
        }
        Duration delay = retryDelay(response);
        if (response.bodyFailure == FailureKind.TRANSPORT || response.bodyFailure == FailureKind.RESPONSE_TOO_LARGE)
            throw RequestFailure.retry(FailureKind.TRANSPORT, delay);
        RequestFailure refusal = response.writeRefusal(objectId);
        if (refusal != null) throw refusal;
        switch (response.status) {
            case 429: case 529: throw RequestFailure.retry(FailureKind.RATE_LIMIT, delay);
            case 409: throw RequestFailure.retry(FailureKind.CONFLICT, delay);
            default: throw RequestFailure.retry(FailureKind.AVAILABILITY, delay);
        }
    }

    Duration retryDelay(Response response) {
        return ProviderHttp.parseRetryAfter(response.headers.first("Retry-After"), now.get());
    }

    private void classifyRead(Response response, String objectId) throws RequestFailure {
        int status = response.status;
        Receipt receipt = response.receipt(objectId);
        if (response.isBlockedRateLimit())
            throw RequestFailure.terminal("providerRejected", FailureKind.PROVIDER_REJECTION, receipt);
        Duration delay = retryDelay(response);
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

        boolean isBlockedRateLimit() {
            return status == 429 && "public_api_request_blocked".equals(errorToken("/additional_data/rate_limit_reason"));
        }

        RequestFailure writeRefusal(String objectId) {
            FailureKind kind;
            switch (status) {
                case 404: return RequestFailure.terminal("notFound", FailureKind.NOT_FOUND, receipt(objectId));
                case 400: kind = FailureKind.VALIDATION; break;
                case 401: kind = FailureKind.AUTHENTICATION; break;
                case 403: kind = FailureKind.AUTHORIZATION; break;
                case 411: case 413: case 414: case 415: case 422: kind = FailureKind.PROVIDER_REJECTION; break;
                case 429:
                    if (!isBlockedRateLimit()) return null;
                    kind = FailureKind.PROVIDER_REJECTION;
                    break;
                default: return null;
            }
            return RequestFailure.terminal("providerRejected", kind, receipt(objectId));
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
            this(branch, kind, receipt, delay, "Notion request could not be completed");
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

        boolean isRetry() {
            return branch.isEmpty();
        }

        <O> MutationAttempt<O> uncertain(String operation, O output) {
            return MutationAttempt.uncertain(output, new Failure(kind, ID, operation, message), receipt);
        }

        <O> MutationAttempt<O> mutation(String operation, O empty) {
            Failure failure = new Failure(kind, ID, operation, message);
            return branch.isEmpty() ? MutationAttempt.retry(failure, delay)
                    : MutationAttempt.branch(branch, empty, receipt, failure);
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
