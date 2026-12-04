// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.io.InputStream;
import java.net.URI;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayDeque;
import java.util.Collections;
import java.util.Iterator;
import java.util.Locale;
import java.util.Map;
import java.util.Objects;
import java.util.TreeSet;
import java.util.regex.Pattern;

/** Reads Confluence Cloud through an Atlassian OAuth connection. */
public final class ConfluenceClient {
    static final ObjectMapper JSON = new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final String ENDPOINT = "https://api.atlassian.com";
    private static final Duration DEFAULT_POLL_INTERVAL = Duration.ofMinutes(1);
    private static final Duration ATTEMPT_BUDGET = Duration.ofSeconds(25);
    private static final Pattern CLOUD_ID = Pattern.compile("[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}");
    private static final JsonNode DEFINITIONS = resource("operation-definitions.json");
    private static final JsonNode AUTHORIZATION = resource("refresh-authorization.json");

    private final String endpoint;
    private final long responseLimit;
    private final CredentialProvider<ConfluenceCredentials> credentialProvider;
    private final ProviderHttpTransport transport;
    private final ManifestCredentialRefreshDriver<ConfluenceCredentials> refresh;
    private final Object siteLock = new Object();
    private String cloudId;
    final Duration pollInterval;
    final ConfluencePollQuota pollQuota = new ConfluencePollQuota();

    /**
     * Bind a gateway and credential source, optionally with a site UUID. Blank selects the only
     * Confluence site in the grant. A zero response limit uses 8 MiB.
     */
    public ConfluenceClient(String endpoint, String cloudId, long maxResponseBytes,
            CredentialProvider<ConfluenceCredentials> credentialProvider, ProviderHttpTransport transport) {
        this(endpoint, cloudId, maxResponseBytes, DEFAULT_POLL_INTERVAL, credentialProvider, transport);
    }

    private ConfluenceClient(String endpoint, String cloudId, long maxResponseBytes, Duration pollInterval,
            CredentialProvider<ConfluenceCredentials> credentialProvider, ProviderHttpTransport transport) {
        this.pollInterval = pollInterval;
        this.endpoint = validateEndpoint(endpoint);
        this.cloudId = cloudId.trim().toLowerCase(Locale.ROOT);
        if (!this.cloudId.isEmpty() && !CLOUD_ID.matcher(this.cloudId).matches())
            throw new IllegalArgumentException("Confluence cloudId must be a site UUID");
        if (maxResponseBytes < 0) throw new IllegalArgumentException("Invalid Confluence response limit");
        this.responseLimit = maxResponseBytes == 0 ? 8L << 20 : maxResponseBytes;
        this.credentialProvider = Objects.requireNonNull(credentialProvider);
        this.transport = Objects.requireNonNull(transport);
        this.refresh = new ManifestCredentialRefreshDriver<>(
                "Confluence", AUTHORIZATION, ConfluenceCredentials.FIELDS, transport,
                Collections.emptyMap(), Instant::now);
    }

    /** Use the saved Atlassian connection and its project-managed OAuth token storage. */
    public static ConfluenceClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration config = project.getConfiguration().getConnections().stream()
                .filter(connection -> "confluence".equals(connection.getConnectorId())
                        && connectionName.equals(connection.getConnectionName()))
                .findFirst().orElseThrow(() -> new IllegalArgumentException("Confluence connection is missing"));
        if (!"atlassian".equals(config.getProvider())) throw new IllegalArgumentException("Confluence provider differs");
        String endpoint = ENDPOINT;
        String cloudId = "";
        long maxResponseBytes = 0;
        Duration pollInterval = DEFAULT_POLL_INTERVAL;
        Iterator<Map.Entry<String, JsonNode>> fields = config.getConfiguration().fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            JsonNode value = field.getValue();
            if (value.isNull() || (value.isTextual() && value.textValue().isEmpty())) continue;
            switch (field.getKey()) {
                case "endpoint": endpoint = ConfluencePages.text(value); break;
                case "cloudId": cloudId = ConfluencePages.text(value); break;
                case "maxResponseBytes":
                    if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Confluence maxResponseBytes");
                    maxResponseBytes = value.longValue();
                    break;
                case "pollInterval":
                    if (!value.isIntegralNumber() || !value.canConvertToLong()
                            || (value.longValue() != 0 && value.longValue() < 10_000_000_000L))
                        throw new IllegalArgumentException("Invalid Confluence pollInterval");
                    if (value.longValue() != 0) pollInterval = Duration.ofNanos(value.longValue());
                    break;
                default: throw new IllegalArgumentException("Unknown Confluence setting");
            }
        }
        AddressPolicy policy = validateEndpoint(endpoint).startsWith("http://")
                ? AddressPolicy.PRIVATE_NETWORK_HTTP : AddressPolicy.PUBLIC_HTTPS;
        return new ConfluenceClient(endpoint, cloudId, maxResponseBytes, pollInterval,
                ConfluenceCredentials.fromProject(project, connectionName),
                new ProviderHttpClient(Duration.ofSeconds(20), policy));
    }

    /** Bind searchPages to this connection. */
    public Query<SearchPagesInput, SearchPagesOutput> searchPages() {
        return new ConfluencePageQueries.Search(this);
    }

    /** Bind getPage to this connection. */
    public Query<GetPageInput, Page> getPage() {
        return new ConfluencePageQueries.Get(this);
    }

    /** Publish a Confluence page by space ID or space key. */
    public Mutation<CreatePageInput, CreatePageOutput> createPage() {
        return new CreatePageOperation(this);
    }

    /** Replace the title and body at the requested next version. */
    public Mutation<UpdatePageInput, UpdatePageOutput> updatePage() {
        return new UpdatePageOperation(this);
    }

    /** Add a footer comment, confirming an earlier send before using another send. */
    public Mutation<AddCommentInput, AddCommentOutput> addComment() {
        return new AddCommentOperation(this);
    }

    Session openSession(Call call) throws ReadFailure, InterruptedException {
        ConfluenceCredentials credential;
        try {
            credential = Credentials.resolveCredential(credentialProvider, call, refresh);
        } catch (ReauthorizationRequiredException | ObjectNotFoundException | ConnectionNotSelectedException
                | CredentialBrokerRejectedException | IllegalArgumentException unavailable) {
            throw ReadFailure.defect(FailureKind.AUTHENTICATION, "Confluence authorization is unavailable");
        } catch (IOException unavailable) {
            throw ReadFailure.retry(FailureKind.AVAILABILITY, "Confluence credentials could not be read", Duration.ZERO);
        }
        if (credential == null || !credential.isAccessTokenValid())
            throw ReadFailure.defect(FailureKind.AUTHENTICATION, "Confluence access token is invalid");
        Session session = new Session(call, credential);
        session.site = resolveSite(session);
        return session;
    }

    boolean needsSiteLookup() {
        synchronized (siteLock) {
            return cloudId.isEmpty();
        }
    }

    private String resolveSite(Session session) throws ReadFailure, InterruptedException {
        synchronized (siteLock) {
            if (!cloudId.isEmpty()) return cloudId;
            TreeSet<String> choices = new TreeSet<>();
            Exchange reply = session.exchange("GET", endpoint + "/oauth/token/accessible-resources", null, session.deadline);
            JsonNode resources;
            try {
                resources = reply.readDocument();
            } catch (ReadFailure failure) {
                if (failure.isRetry()) throw failure;
                FailureKind kind = failure.kind == FailureKind.RESPONSE_TOO_LARGE
                        ? FailureKind.PROTOCOL : failure.kind;
                throw ReadFailure.defect(kind, failure.getMessage());
            }
            if (!resources.isArray()) throw ReadFailure.defect(FailureKind.PROTOCOL, "Confluence site list is invalid");
            for (JsonNode site : resources) {
                String id = site.path("id").asText("").toLowerCase(Locale.ROOT);
                if (!CLOUD_ID.matcher(id).matches()) continue;
                for (JsonNode scope : site.path("scopes")) {
                    if (scope.isTextual() && scope.textValue().contains("confluence")) {
                        choices.add(id);
                        break;
                    }
                }
            }
            if (choices.isEmpty()) throw ReadFailure.defect(FailureKind.AUTHORIZATION, "The grant covers no Confluence sites");
            if (choices.size() != 1) throw ReadFailure.defect(FailureKind.VALIDATION, "Choose one Confluence site in the connection");
            cloudId = choices.first();
            return cloudId;
        }
    }

    final class Session {
        private final Call call;
        private final ConfluenceCredentials initial;
        private final Instant deadline = Instant.now().plus(ATTEMPT_BUDGET);
        private ConfluenceCredentials credential;
        private String site;

        Session(Call call, ConfluenceCredentials credential) {
            this.call = call;
            this.credential = this.initial = credential;
        }

        String cloudId() {
            return site;
        }

        Exchange get(String path) throws ReadFailure, InterruptedException {
            return exchange("GET", endpoint + "/ex/confluence/" + site + path, null, deadline);
        }

        Exchange write(String method, String path, byte[] body, Instant writeDeadline)
                throws InterruptedException {
            Instant end = writeDeadline != null && writeDeadline.isBefore(deadline) ? writeDeadline : deadline;
            return exchange(method, endpoint + "/ex/confluence/" + site + path, body, end);
        }

        Receipt receipt(Exchange response, String objectId) {
            return new Receipt(call.getId(), "confluence", Rfc3339NanoTimestamp.now(),
                    call.getIdempotencyKey(), containsSecret(objectId) ? "" : objectId,
                    response == null ? "" : response.requestId, Collections.emptyMap());
        }

        private Exchange exchange(String method, String url, byte[] body, Instant end)
                throws InterruptedException {
            Exchange first = send(method, url, body, end);
            if (first.status != 401 || !(credentialProvider instanceof RejectedCredentialRefreshingProvider)) return first;
            try {
                ConfluenceCredentials replacement = Credentials.resolveCredentialAfterRejection(
                        credentialProvider, call, refresh);
                if (replacement == null || !replacement.isAccessTokenValid()) return first;
                credential = replacement;
            } catch (IOException | RuntimeException unavailable) {
                return first;
            }
            return send(method, url, body, end);
        }

        private Exchange send(String method, String url, byte[] body, Instant end) throws InterruptedException {
            Duration remaining = Duration.between(Instant.now(), end);
            if (remaining.isNegative() || remaining.isZero()) return Exchange.transport(true);
            ProviderHttpRequest.Builder request = ProviderHttpRequest.newBuilder(method, url)
                    .header("Authorization", "Bearer " + credential.accessToken.reveal())
                    .header("Accept", "application/json").timeout(remaining);
            if (body != null) request.header("Content-Type", "application/json").body(body);
            try (ProviderHttpResponse response = transport.send(request.build())) {
                int status = response.getStatusCode();
                Exchange exchange = metadata(status, response.getHeaders());
                try {
                    boolean success = status >= 200 && status < 300;
                    byte[] wire = response.readBoundedBody(success ? responseLimit : ProviderHttp.MAX_ERROR_BODY_BYTES);
                    if (!success) return exchange;
                    String text = StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(wire)).toString();
                    JsonNode decoded = JSON.readTree(text);
                    if (decoded == null || containsSecret(text) || reflectsSecret(decoded)) {
                        exchange.bodyFailure = FailureKind.PROTOCOL;
                    } else {
                        exchange.document = decoded;
                    }
                } catch (BodyTooLargeException oversized) {
                    exchange.bodyFailure = FailureKind.RESPONSE_TOO_LARGE;
                } catch (java.nio.charset.CharacterCodingException | com.fasterxml.jackson.core.JacksonException malformed) {
                    exchange.bodyFailure = FailureKind.PROTOCOL;
                } catch (IOException interrupted) {
                    exchange.bodyFailure = FailureKind.TRANSPORT;
                }
                return exchange;
            } catch (ProviderTransportException error) {
                if (error.getStatusCode() != null) {
                    Exchange exchange = metadata(error.getStatusCode(), error.getHeaders());
                    exchange.bodyFailure = FailureKind.TRANSPORT;
                    return exchange;
                }
                return Exchange.transport(error.isProvablyNotSent());
            } catch (AddressRefusalException refused) {
                return Exchange.transport(true);
            } catch (IOException error) {
                return Exchange.transport(false);
            }
        }

        private Exchange metadata(int status, ProviderHttpHeaders headers) {
            String trace = headers.first("Atl-Traceid");
            if (trace == null || trace.length() > 128 || !trace.matches("[!-~]*") || containsSecret(trace)) trace = "";
            return new Exchange(status, trace, ProviderHttp.parseRetryAfter(headers.first("Retry-After"), Instant.now()));
        }

        private boolean containsSecret(String text) {
            return credential.containsSecret(text) || initial != credential && initial.containsSecret(text);
        }

        private boolean reflectsSecret(JsonNode root) {
            ArrayDeque<JsonNode> pending = new ArrayDeque<>();
            pending.push(root);
            while (!pending.isEmpty()) {
                JsonNode node = pending.pop();
                if (node.isTextual() && containsSecret(node.textValue())) return true;
                Iterator<String> fields = node.fieldNames();
                while (fields.hasNext()) if (containsSecret(fields.next())) return true;
                node.elements().forEachRemaining(pending::push);
            }
            return false;
        }
    }

    static final class Exchange {
        final int status;
        final String requestId;
        final Duration retryAfter;
        JsonNode document;
        FailureKind bodyFailure;
        boolean isProvablyNotSent;

        Exchange(int status, String requestId, Duration retryAfter) {
            this.status = status;
            this.requestId = requestId;
            this.retryAfter = retryAfter;
        }

        static Exchange transport(boolean isProvablyNotSent) {
            Exchange failed = new Exchange(0, "", Duration.ZERO);
            failed.isProvablyNotSent = isProvablyNotSent;
            failed.bodyFailure = FailureKind.TRANSPORT;
            return failed;
        }

        WriteClassification classifyWrite() {
            if (status >= 200 && status < 300) {
                return new WriteClassification(WriteOutcome.ACCEPTED,
                        bodyFailure == null ? FailureKind.PROTOCOL : bodyFailure, Duration.ZERO);
            }
            if (status == 0) return new WriteClassification(
                    isProvablyNotSent ? WriteOutcome.NOT_APPLIED : WriteOutcome.AMBIGUOUS,
                    FailureKind.TRANSPORT, Duration.ZERO);
            if (status == 429 || status == 503)
                return new WriteClassification(WriteOutcome.NOT_APPLIED,
                        status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY, retryAfter);
            if (bodyFailure == FailureKind.TRANSPORT || bodyFailure == FailureKind.RESPONSE_TOO_LARGE)
                return new WriteClassification(WriteOutcome.AMBIGUOUS, FailureKind.TRANSPORT, Duration.ZERO);
            switch (status) {
                case 400: case 401: case 403: case 404: case 411: case 413: case 414: case 415: case 422:
                    return new WriteClassification(WriteOutcome.REFUSED, statusKind(status), Duration.ZERO);
                default:
                    return new WriteClassification(WriteOutcome.AMBIGUOUS, FailureKind.AVAILABILITY, retryAfter);
            }
        }

        JsonNode readDocument() throws ReadFailure {
            if (status == 429) throw ReadFailure.retry(FailureKind.RATE_LIMIT, "Confluence rate limited the request", retryAfter);
            if (status == 408 || status >= 500)
                throw ReadFailure.retry(FailureKind.AVAILABILITY, "Confluence is temporarily unavailable", retryAfter);
            if (status >= 400) throw new ReadFailure("providerRejected", statusKind(status),
                    "Confluence rejected the request", Duration.ZERO);
            if (bodyFailure == FailureKind.TRANSPORT)
                throw ReadFailure.retry(bodyFailure, "Confluence response was interrupted", Duration.ZERO);
            if (status < 200 || status >= 300 || document == null || document.isNull())
                throw ReadFailure.invalid(bodyFailure == null ? FailureKind.PROTOCOL : bodyFailure);
            return document;
        }
    }

    enum WriteOutcome { ACCEPTED, NOT_APPLIED, REFUSED, AMBIGUOUS }

    static final class WriteClassification {
        final WriteOutcome outcome;
        final FailureKind kind;
        final Duration retryAfter;

        WriteClassification(WriteOutcome outcome, FailureKind kind, Duration retryAfter) {
            this.outcome = outcome;
            this.kind = kind;
            this.retryAfter = retryAfter;
        }
    }

    static final class ReadFailure extends Exception {
        final String branch;
        final FailureKind kind;
        final Duration delay;

        ReadFailure(String branch, FailureKind kind, String message, Duration delay) {
            super(message);
            this.branch = branch;
            this.kind = kind;
            this.delay = delay;
        }

        static ReadFailure invalid(FailureKind kind) {
            return new ReadFailure("invalidResponse", kind, "Confluence returned an unusable response", Duration.ZERO);
        }

        static ReadFailure defect(FailureKind kind, String message) {
            return new ReadFailure("defect", kind, message, Duration.ZERO);
        }

        static ReadFailure retry(FailureKind kind, String message, Duration delay) {
            return new ReadFailure("", kind, message, delay);
        }

        boolean isRetry() {
            return branch.isEmpty();
        }

        <Output> QueryAttempt<Output> attempt(String operation, String selected, Output output, Receipt receipt) {
            Failure failure = new Failure(kind, "confluence", operation, getMessage());
            return isRetry() ? QueryAttempt.retry(failure, delay) : QueryAttempt.branch(selected, output, receipt, failure);
        }
    }

    static QueryDefinition queryDefinition(String name) {
        try {
            QueryDefinition definition = JSON.treeToValue(DEFINITIONS.required(name), QueryDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Confluence query declaration", invalid);
        }
    }

    static MutationDefinition mutationDefinition(String name) {
        try {
            MutationDefinition definition = JSON.treeToValue(DEFINITIONS.required(name), MutationDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Confluence mutation declaration", invalid);
        }
    }

    static JsonNode resource(String name) {
        try (InputStream stream = ConfluenceClient.class.getResourceAsStream(
                "/META-INF/dex-connectors/atlassian/confluence/" + name)) {
            return JSON.readTree(Objects.requireNonNull(stream));
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Confluence package resource", invalid);
        }
    }

    static FailureKind statusKind(int status) {
        switch (status) {
            case 400: return FailureKind.VALIDATION;
            case 401: return FailureKind.AUTHENTICATION;
            case 403: return FailureKind.AUTHORIZATION;
            case 404: return FailureKind.NOT_FOUND;
            case 409: return FailureKind.CONFLICT;
            default: return FailureKind.PROVIDER_REJECTION;
        }
    }

    private static String validateEndpoint(String endpoint) {
        String validated = ProviderHttp.validateBaseUrl(endpoint.isEmpty() ? ENDPOINT : endpoint);
        URI address = URI.create(validated);
        if ("http".equalsIgnoreCase(address.getScheme())
                && !address.getHost().matches("(?i)localhost|127\\.[0-9]+\\.[0-9]+\\.[0-9]+|\\[::1\\]"))
            throw new IllegalArgumentException("Confluence HTTP gateway must be loopback");
        return validated;
    }
}
