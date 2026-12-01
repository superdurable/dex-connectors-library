// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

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

/** Reads Jira Cloud through an Atlassian OAuth connection. */
public final class JiraClient {
    static final ObjectMapper JSON = new ObjectMapper()
            .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
            .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS);
    private static final String ENDPOINT = "https://api.atlassian.com";
    private static final Duration DEFAULT_POLL_INTERVAL = Duration.ofSeconds(30);
    private static final Duration REQUEST_TIMEOUT = Duration.ofSeconds(20);
    private static final Duration ATTEMPT_BUDGET = Duration.ofSeconds(25);
    private static final Pattern CLOUD_ID = Pattern.compile("[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}");
    private static final JsonNode DEFINITIONS = resource("operation-definitions.json");
    private static final JsonNode AUTHORIZATION = resource("refresh-authorization.json");

    private final String endpoint;
    private final long responseLimit;
    private final CredentialProvider<JiraCredentials> credentialProvider;
    private final ProviderHttpTransport transport;
    private final ManifestCredentialRefreshDriver<JiraCredentials> refresh;
    private final String cloudId;
    private final Object siteLock = new Object();
    private String resolvedCloudId = "";
    final Duration pollInterval;
    final JiraPollQuota pollQuota = new JiraPollQuota();

    /**
     * Bind a gateway and credential source, optionally with a site UUID. Blank selects the only
     * Jira site in the grant. A zero response limit uses 4 MiB.
     *
     * @param endpoint absolute HTTPS gateway URL, or blank for Atlassian's gateway
     * @param cloudId site UUID, or blank to look up the sole authorized site
     * @param maxResponseBytes maximum successful response bytes
     * @param credentialProvider source of Atlassian credentials for this connection
     * @param transport HTTP transport for provider requests
     */
    public JiraClient(String endpoint, String cloudId, long maxResponseBytes,
            CredentialProvider<JiraCredentials> credentialProvider, ProviderHttpTransport transport) {
        this(endpoint, cloudId, maxResponseBytes, DEFAULT_POLL_INTERVAL, credentialProvider, transport);
    }

    private JiraClient(String endpoint, String cloudId, long maxResponseBytes, Duration pollInterval,
            CredentialProvider<JiraCredentials> credentialProvider, ProviderHttpTransport transport) {
        this.pollInterval = pollInterval;
        this.endpoint = validateEndpoint(endpoint);
        this.cloudId = cloudId.trim().toLowerCase(Locale.ROOT);
        if (!this.cloudId.isEmpty() && !CLOUD_ID.matcher(this.cloudId).matches())
            throw new IllegalArgumentException("Jira cloudId must be a site UUID");
        if (maxResponseBytes < 0) throw new IllegalArgumentException("Invalid Jira response limit");
        this.responseLimit = maxResponseBytes == 0 ? 4L << 20 : maxResponseBytes;
        this.credentialProvider = Objects.requireNonNull(credentialProvider);
        this.transport = Objects.requireNonNull(transport);
        this.refresh = new ManifestCredentialRefreshDriver<>(
                "Jira", AUTHORIZATION, JiraCredentials.FIELDS, transport,
                Collections.emptyMap(), Instant::now);
    }

    /**
     * Use the saved Atlassian connection and its project-managed OAuth token storage.
     *
     * @param project loaded project configuration and credential storage
     * @param connectionName the configured Jira connection name
     * @return the bound connector client
     */
    public static JiraClient fromProject(LoadedProject project, String connectionName) {
        ConnectionConfiguration config = project.getConfiguration().getConnections().stream()
                .filter(connection -> "jira".equals(connection.getConnectorId())
                        && connectionName.equals(connection.getConnectionName()))
                .findFirst().orElseThrow(() -> new IllegalArgumentException("Jira connection is missing"));
        if (!"atlassian".equals(config.getProvider())) throw new IllegalArgumentException("Jira provider differs");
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
                case "endpoint": endpoint = JiraIssueWire.text(value); break;
                case "cloudId": cloudId = JiraIssueWire.text(value); break;
                case "maxResponseBytes":
                    if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0)
                        throw new IllegalArgumentException("Invalid Jira maxResponseBytes");
                    maxResponseBytes = value.longValue();
                    break;
                case "pollInterval":
                    if (!value.isIntegralNumber() || !value.canConvertToLong()
                            || (value.longValue() != 0 && value.longValue() < 5_000_000_000L))
                        throw new IllegalArgumentException("Invalid Jira pollInterval");
                    if (value.longValue() != 0) pollInterval = Duration.ofNanos(value.longValue());
                    break;
                default: throw new IllegalArgumentException("Unknown Jira setting");
            }
        }
        AddressPolicy policy = validateEndpoint(endpoint).startsWith("http://")
                ? AddressPolicy.PRIVATE_NETWORK_HTTP : AddressPolicy.PUBLIC_HTTPS;
        return new JiraClient(endpoint, cloudId, maxResponseBytes, pollInterval,
                JiraCredentials.fromProject(project, connectionName),
                new ProviderHttpClient(REQUEST_TIMEOUT, policy));
    }

    /**
     * Bind the enhanced JQL search to this connection.
     *
     * @return the read-only search operation for Dex Execute
     */
    public Query<SearchIssuesInput, SearchIssuesOutput> searchIssues() {
        return new JiraIssueQueries.Search(this);
    }

    /**
     * Bind read by key or numeric ID to this connection.
     *
     * @return the read-only issue lookup operation for Dex Execute
     */
    public Query<GetIssueInput, Issue> getIssue() {
        return new JiraIssueQueries.Get(this);
    }

    /**
     * Bind issue creation to this Jira connection.
     *
     * @return the fenced creation Mutation for synchronous Dex Execute
     */
    public Mutation<CreateIssueInput, CreateIssueOutput> createIssue() {
        return new JiraCreateIssue(this);
    }

    /**
     * Bind comment creation to this Jira connection.
     *
     * @return the fenced comment Mutation for synchronous Dex Execute
     */
    public Mutation<AddCommentInput, AddCommentOutput> addComment() {
        return new JiraAddComment(this);
    }

    /**
     * Bind a workflow transition to this Jira connection.
     *
     * @return the Mutation that checkpoints the chosen source and destination before applying it
     */
    public Mutation<TransitionIssueInput, TransitionIssueOutput> transitionIssue() {
        return new JiraTransitionIssue(this);
    }

    Session openSession(Call call) throws ReadFailure, InterruptedException {
        return authenticate(call, false);
    }

    Session openPollSession(Call call) throws ReadFailure, InterruptedException {
        return authenticate(call, true);
    }

    private Session authenticate(Call call, boolean isPoll) throws ReadFailure, InterruptedException {
        JiraCredentials credential;
        try {
            credential = Credentials.resolveCredential(credentialProvider, call, refresh);
        } catch (ReauthorizationRequiredException | ObjectNotFoundException | ConnectionNotSelectedException
                | CredentialBrokerRejectedException | IllegalArgumentException unavailable) {
            throw ReadFailure.defect(FailureKind.AUTHENTICATION, "Jira authorization is unavailable");
        } catch (IOException unavailable) {
            throw ReadFailure.retry(FailureKind.AVAILABILITY, "Jira credentials could not be read", Duration.ZERO);
        }
        if (credential == null || !credential.isAccessTokenValid())
            throw ReadFailure.defect(FailureKind.AUTHENTICATION, "Jira access token is invalid");
        Session session = new Session(call, credential, isPoll ? null : Instant.now().plus(ATTEMPT_BUDGET));
        session.site = resolveSite(session);
        return session;
    }

    boolean needsSiteLookup() {
        synchronized (siteLock) {
            return cloudId.isEmpty() && resolvedCloudId.isEmpty();
        }
    }

    private String resolveSite(Session session) throws ReadFailure, InterruptedException {
        if (!cloudId.isEmpty()) return cloudId;
        synchronized (siteLock) {
            if (resolvedCloudId.isEmpty()) resolvedCloudId = lookUpSite(session);
            return resolvedCloudId;
        }
    }

    private String lookUpSite(Session session) throws ReadFailure, InterruptedException {
        Exchange reply = session.exchange("GET", endpoint + "/oauth/token/accessible-resources", null, session.requestDeadline());
        if (reply.status == 0) {
            throw ReadFailure.retry(FailureKind.TRANSPORT, "Atlassian site lookup is temporarily unavailable", Duration.ZERO);
        }
        if (reply.status == 429) {
            throw ReadFailure.retry(FailureKind.RATE_LIMIT, "Atlassian rate limited the site lookup", reply.retryAfter);
        }
        if (reply.status == 408 || reply.status >= 500 || reply.bodyFailure == FailureKind.TRANSPORT) {
            throw ReadFailure.retry(FailureKind.AVAILABILITY, "Atlassian site lookup is temporarily unavailable", Duration.ZERO);
        }
        if (reply.status < 200 || reply.status >= 300) {
            throw ReadFailure.defect(statusKind(reply.status), "Atlassian rejected the site lookup");
        }

        TreeSet<String> choices = new TreeSet<>();
        try {
            if (reply.document == null) throw new IllegalArgumentException("Missing Jira site list");
            for (JsonNode resource : JiraIssueWire.array(reply.document)) {
                JsonNode site = JiraIssueWire.object(resource);
                String id = JiraIssueWire.text(site.path("id")).toLowerCase(Locale.ROOT);
                boolean isJira = false;
                for (JsonNode scope : JiraIssueWire.array(site.path("scopes"))) {
                    String name = JiraIssueWire.text(scope);
                    if ("read:jira-work".equals(name) || "write:jira-work".equals(name)) isJira = true;
                }
                if (isJira && CLOUD_ID.matcher(id).matches()) choices.add(id);
            }
        } catch (IllegalArgumentException invalid) {
            throw ReadFailure.defect(FailureKind.PROTOCOL, "Atlassian returned an invalid site list");
        }
        if (choices.isEmpty()) {
            throw ReadFailure.defect(FailureKind.AUTHORIZATION, "The grant covers no Jira sites");
        }
        if (choices.size() > 1) {
            throw ReadFailure.defect(FailureKind.VALIDATION, "Choose one Jira site in the connection");
        }
        return choices.first();
    }

    final class Session {
        private final Call call;
        private final JiraCredentials initial;
        private final Instant executeDeadline;
        private JiraCredentials credential;
        private String site;

        Session(Call call, JiraCredentials credential, Instant executeDeadline) {
            this.call = call;
            this.credential = this.initial = credential;
            this.executeDeadline = executeDeadline;
        }

        String cloudId() {
            return site;
        }

        Exchange read(String method, String path, byte[] body) throws InterruptedException {
            return exchange(method, endpoint + "/ex/jira/" + site + "/rest/api/3" + path, body, requestDeadline());
        }

        Exchange write(String path, byte[] body, Instant dispatchDeadline) throws InterruptedException {
            Instant deadline = requestDeadline();
            Instant end = dispatchDeadline.isBefore(deadline) ? dispatchDeadline : deadline;
            return send("POST", endpoint + "/ex/jira/" + site + "/rest/api/3" + path, body, end);
        }

        private Instant requestDeadline() {
            return executeDeadline == null ? Instant.now().plus(REQUEST_TIMEOUT) : executeDeadline;
        }

        Receipt receipt(Exchange response, String objectId) {
            return new Receipt(call.getId(), "jira", Rfc3339NanoTimestamp.now(),
                    call.getIdempotencyKey(), containsSecret(objectId) ? "" : objectId,
                    response == null ? "" : response.requestId, Collections.emptyMap());
        }

        private Exchange exchange(String method, String url, byte[] body, Instant end)
                throws InterruptedException {
            Exchange first = send(method, url, body, end);
            return first.status == 401 && refreshRejected() ? send(method, url, body, end) : first;
        }

        boolean refreshRejected() throws InterruptedException {
            if (!(credentialProvider instanceof RejectedCredentialRefreshingProvider)) return false;
            try {
                JiraCredentials replacement = Credentials.resolveCredentialAfterRejection(
                        credentialProvider, call, refresh);
                if (replacement == null || !replacement.isAccessTokenValid()) return false;
                credential = replacement;
                return true;
            } catch (IOException | RuntimeException unavailable) {
                return false;
            }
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
                    String text = StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(wire)).toString();
                    if (containsSecret(text)) {
                        exchange.bodyFailure = FailureKind.PROTOCOL;
                        return exchange;
                    }
                    JsonNode decoded = JSON.readTree(text);
                    if (decoded != null && reflectsSecret(decoded)) {
                        exchange.bodyFailure = FailureKind.PROTOCOL;
                    } else {
                        exchange.document = decoded;
                    }
                } catch (BodyTooLargeException oversized) {
                    exchange.bodyFailure = FailureKind.RESPONSE_TOO_LARGE;
                } catch (java.nio.charset.CharacterCodingException | com.fasterxml.jackson.core.JacksonException malformed) {
                    // A fully read non-JSON refusal still has a definite status.
                    exchange.document = null;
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
            String trace = "";
            for (String name : new String[]{"X-Arequestid", "Atl-Traceid"}) {
                String candidate = headers.first(name);
                if (candidate != null && candidate.matches("[!-~]{1,128}") && !containsSecret(candidate)) {
                    trace = candidate;
                    break;
                }
            }
            String retryAfter = headers.first("Retry-After");
            Exchange response = new Exchange(status, trace, ProviderHttp.parseRetryAfter(retryAfter, Instant.now()));
            response.providerDate = headers.first("Date");
            response.hasRetryAfter = retryAfter != null && !retryAfter.isEmpty();
            return response;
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
        String providerDate;
        boolean hasRetryAfter;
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
            failed.bodyFailure = FailureKind.TRANSPORT;
            failed.isProvablyNotSent = isProvablyNotSent;
            return failed;
        }

        JsonNode readDocument() throws ReadFailure {
            if (status == 429) throw ReadFailure.retry(FailureKind.RATE_LIMIT, "Jira rate limited the request", retryAfter);
            if (status == 408 || status >= 500)
                throw ReadFailure.retry(FailureKind.AVAILABILITY, "Jira is temporarily unavailable", retryAfter);
            if (status >= 400) throw new ReadFailure("providerRejected", statusKind(status),
                    "Jira rejected the request", Duration.ZERO);
            if (bodyFailure == FailureKind.TRANSPORT)
                throw ReadFailure.retry(bodyFailure, "Jira response was interrupted", Duration.ZERO);
            if (status < 200 || status >= 300 || document == null || document.isNull())
                throw ReadFailure.invalid(bodyFailure == null ? FailureKind.PROTOCOL : bodyFailure);
            return document;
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
            return new ReadFailure("invalidResponse", kind, "Jira returned an unusable response", Duration.ZERO);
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
            Failure failure = new Failure(kind, "jira", operation, getMessage());
            return isRetry() ? QueryAttempt.retry(failure, delay) : QueryAttempt.branch(selected, output, receipt, failure);
        }
    }

    static QueryDefinition queryDefinition(String name) {
        try {
            QueryDefinition definition = JSON.treeToValue(DEFINITIONS.required(name), QueryDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Jira query declaration", invalid);
        }
    }

    static MutationDefinition mutationDefinition(String name) {
        try {
            MutationDefinition definition = JSON.treeToValue(DEFINITIONS.required(name), MutationDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Jira mutation declaration", invalid);
        }
    }

    static JsonNode resource(String name) {
        try (InputStream stream = JiraClient.class.getResourceAsStream(
                "/META-INF/dex-connectors/atlassian/jira/" + name)) {
            return JSON.readTree(Objects.requireNonNull(stream));
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid Jira package resource", invalid);
        }
    }

    static FailureKind statusKind(int status) {
        switch (status) {
            case 400: return FailureKind.VALIDATION;
            case 401: return FailureKind.AUTHENTICATION;
            case 403: return FailureKind.AUTHORIZATION;
            case 404: return FailureKind.NOT_FOUND;
            case 409: return FailureKind.CONFLICT;
            case 429: return FailureKind.RATE_LIMIT;
            case 503: return FailureKind.AVAILABILITY;

            default: return FailureKind.PROVIDER_REJECTION;
        }
    }

    private static String validateEndpoint(String endpoint) {
        if (endpoint.indexOf('\\') >= 0) throw new IllegalArgumentException("Invalid Jira gateway");
        String validated = ProviderHttp.validateBaseUrl(endpoint.isEmpty() ? ENDPOINT : endpoint);
        URI address = URI.create(validated);
        if ("http".equalsIgnoreCase(address.getScheme())
                && !address.getHost().matches("(?i)localhost|127\\.[0-9]+\\.[0-9]+\\.[0-9]+|\\[::1\\]"))
            throw new IllegalArgumentException("Jira HTTP gateway must be loopback");
        return validated;
    }
}
