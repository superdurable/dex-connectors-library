// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CredentialProvider;
import io.superdurable.dexconnectors.sdk.Credentials;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationAttempt;
import io.superdurable.dexconnectors.sdk.MutationDefinition;
import io.superdurable.dexconnectors.sdk.ReauthorizationRequiredException;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.RejectedCredentialRefreshingProvider;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionConfiguration;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionNotSelectedException;
import io.superdurable.dexconnectors.sdk.projectconfig.CredentialBrokerRejectedException;
import io.superdurable.dexconnectors.sdk.projectconfig.ObjectNotFoundException;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionKey;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.projectconfig.RefreshingProjectCredentialProvider;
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
import java.time.DateTimeException;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayDeque;
import java.util.Arrays;
import java.util.Collections;
import java.util.Deque;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.function.Supplier;

/** Binds GitHub REST queries to a named connection and managed OAuth credentials. */
public final class GitHubClient {
    static final String ID = "github";
    static final String PUBLIC_METHOD = "github-oauth";
    static final String REPOSITORY_METHOD = "github-oauth-repository";
    static final String PROJECTS_METHOD = "github-oauth-projects";
    static final ObjectMapper JSON = new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = resource("operation-definitions.json");
    private static final JsonNode AUTHORIZATION = resource("refresh-authorization.json");
    private static final Duration TOKEN_TIMEOUT = Duration.ofSeconds(15);
    private static final Set<String> PUBLIC_SCOPES = Collections.unmodifiableSet(
            new HashSet<>(Arrays.asList("read:user", "user:email")));
    private static final Set<String> PROJECTS_SCOPES = Collections.unmodifiableSet(
            new HashSet<>(Arrays.asList("project", "repo")));

    final GitHubConfig config;
    private final CredentialProvider<GitHubCredentials> credentials;
    private final ProviderHttpTransport requests;
    private final ManifestCredentialRefreshDriver<GitHubCredentials> refresh;
    private final Supplier<Instant> now;

    /** Construct a client with separate API and token transports and a rate-limit clock. */
    public GitHubClient(GitHubConfig config, CredentialProvider<GitHubCredentials> credentials,
            ProviderHttpTransport requests, ProviderHttpTransport tokens, Supplier<Instant> now) {
        this.config = Objects.requireNonNull(config);
        this.credentials = Objects.requireNonNull(credentials);
        this.requests = Objects.requireNonNull(requests);
        this.now = Objects.requireNonNull(now);
        refresh = new ManifestCredentialRefreshDriver<>("GitHub", AUTHORIZATION, GitHubCredentials.ACCESSOR,
                Objects.requireNonNull(tokens), Collections.emptyMap(), now);
    }

    /** Resolve the named GitHub connection including its settings and OAuth refresh state. */
    public static GitHubClient fromProject(LoadedProject project, String name) {
        ConnectionConfiguration connection = project.getConfiguration().getConnections().stream()
                .filter(candidate -> ID.equals(candidate.getConnectorId()) && name.equals(candidate.getConnectionName()))
                .findFirst().orElseThrow(() -> new IllegalArgumentException("GitHub connection is missing"));
        String method = connection.getAuthMethodId() == null ? "" : connection.getAuthMethodId();
        if (!ID.equals(connection.getProvider()) || !isMethod(method))
            throw new IllegalArgumentException("GitHub connection identity differs");
        GitHubConfig config = new GitHubConfig(connection.getConfiguration());
        CredentialProvider<GitHubCredentials> provider = new RefreshingProjectCredentialProvider<>(
                project.getConnections(), new ConnectionKey(ID, name),
                material -> GitHubCredentials.fromMaterial(material, method), GitHubCredentials::toMaterial,
                material -> GitHubCredentials.fromMaterial(material, method));
        AddressPolicy policy = config.baseUrl.startsWith("http://") ? AddressPolicy.LOOPBACK_ONLY : AddressPolicy.PUBLIC_HTTPS;
        return new GitHubClient(config, provider, new ProviderHttpClient(config.timeout, policy),
                new ProviderHttpClient(TOKEN_TIMEOUT, AddressPolicy.PUBLIC_HTTPS), Instant::now);
    }

    /** Bind the query that reads the authorized profile and its primary verified email. */
    public Query<GetAuthenticatedProfileInput, AuthenticatedProfile> getAuthenticatedProfile() {
        return GitHubQueries.getAuthenticatedProfile(this);
    }

    /** Bind the query that lists public repositories owned by a GitHub login. */
    public Query<ListPublicRepositoriesInput, PublicRepositories> listPublicRepositories() {
        return GitHubQueries.listPublicRepositories(this);
    }

    /** Bind the query that reads a bounded repository release page. */
    public Query<ListReleasesInput, ReleasePage> listReleases() {
        return GitHubQueries.listReleases(this);
    }

    /** Bind the query that reads a page of merged pull requests. */
    public Query<ListMergedPullRequestsInput, MergedPullRequestPage> listMergedPullRequests() {
        return GitHubRepositoryQueries.listMergedPullRequests(this);
    }

    /** Bind the query that reads the files changed by a pull request. */
    public Query<ListPullRequestFilesInput, PullRequestFilePage> listPullRequestFiles() {
        return GitHubRepositoryQueries.listPullRequestFiles(this);
    }

    /** Bind the query that reads a page of commits. */
    public Query<ListCommitsInput, CommitPage> listCommits() {
        return GitHubRepositoryQueries.listCommits(this);
    }

    /** Bind the query that reads a page of repository issues. */
    public Query<ListIssuesInput, IssuePage> listIssues() {
        return GitHubRepositoryQueries.listIssues(this);
    }

    /** Bind the repeat-safe mutation that closes or reopens an issue. */
    public Mutation<SetIssueStateInput, UpdatedIssueState> setIssueState() {
        return GitHubIssueUpdates.setIssueState(this);
    }

    /** Bind the repeat-safe mutation that replaces the complete issue label set. */
    public Mutation<ReplaceIssueLabelsInput, ReplacedIssueLabels> replaceIssueLabels() {
        return GitHubIssueUpdates.replaceIssueLabels(this);
    }

    /** Bind the mutation that creates an issue with bounded resend and read-back. */
    public Mutation<CreateIssueInput, CreatedIssue> createIssue() {
        return GitHubIssueCreation.createIssue(this);
    }

    /** Bind the mutation that creates an issue comment with bounded resend and read-back. */
    public Mutation<CreateIssueCommentInput, CreatedIssueComment> createIssueComment() {
        return GitHubIssueCreation.createIssueComment(this);
    }

    Session open(Call call) throws RequestFailure, InterruptedException {
        try {
            return resolve(call);
        } catch (RequestFailure unavailable) {
            throw missingAuthorization();
        }
    }

    Session openForWrite(Call call) throws RequestFailure, InterruptedException {
        Session session = resolve(call);
        if (!canWriteIssues(session.material.authMethod))
            throw new RequestFailure("insufficientScope", FailureKind.AUTHORIZATION, Receipt.empty());
        return session;
    }

    private Session resolve(Call call) throws RequestFailure, InterruptedException {
        GitHubCredentials material;
        try {
            material = Credentials.resolveCredential(credentials, call, refresh);
        } catch (IOException | RuntimeException unavailable) {
            if (isTerminalCredentialError(unavailable)) throw missingAuthorization();
            throw RequestFailure.retry(FailureKind.AUTHENTICATION, Duration.ZERO);
        }
        if (!valid(material)) throw missingAuthorization();
        return new Session(call, material);
    }

    private static boolean isTerminalCredentialError(Throwable problem) {
        Throwable current = problem;
        for (int depth = 0; depth < 32 && current != null; depth++, current = current.getCause()) {
            if (current instanceof ReauthorizationRequiredException || current instanceof ObjectNotFoundException
                    || current instanceof ConnectionNotSelectedException || current instanceof CredentialBrokerRejectedException
                    || current instanceof IllegalArgumentException) return true;
        }
        return false;
    }

    private static RequestFailure missingAuthorization() {
        return new RequestFailure("defect", FailureKind.AUTHENTICATION, Receipt.empty());
    }

    final class Session {
        private final Call call;
        private GitHubCredentials material;

        private Session(Call call, GitHubCredentials material) {
            this.call = call;
            this.material = material;
        }

        void requireIssueScopes(Response response, Receipt receipt) throws RequestFailure {
            if (!isMethod(material.authMethod)) {
                throw new RequestFailure("insufficientScope", FailureKind.AUTHORIZATION, receipt);
            }
            Set<String> expected = PUBLIC_SCOPES;
            if (REPOSITORY_METHOD.equals(material.authMethod)) expected = Collections.singleton("repo");
            if (PROJECTS_METHOD.equals(material.authMethod)) expected = PROJECTS_SCOPES;
            response.requireScopes(expected, receipt);
        }

        Response get(String path, Map<String, List<String>> parameters) throws RequestFailure, InterruptedException {
            String encoded = ProviderHttp.encodeQueryValues(parameters);
            String target = config.baseUrl + path + (encoded.isEmpty() ? "" : "?" + encoded);
            return sendRepeatable("GET", target, null);
        }

        Response getForReadBack(String path, Map<String, List<String>> parameters)
                throws RequestFailure, InterruptedException {
            return new Session(call, material).get(path, parameters);
        }

        Response create(String path, byte[] payload, Instant deadline) throws IOException {
            Duration timeLeft = Duration.between(Instant.now(), deadline);
            if (timeLeft.isNegative() || timeLeft.isZero()) throw new ProviderTransportException(true, null, null);
            ProviderHttpRequest request = request(material, "POST", config.baseUrl + path, payload)
                    .timeout(timeLeft).build();
            try {
                return capture(requests.send(request), material, FailureKind.TRANSPORT);
            } catch (ProviderTransportException transport) {
                if (transport.getStatusCode() == null) throw transport;
                ProviderHttpHeaders headers = transport.getHeaders() == null ? ProviderHttpHeaders.EMPTY : transport.getHeaders();
                return unreadable(transport.getStatusCode(), headers);
            }
        }

        Response unreadable(int status, ProviderHttpHeaders headers) {
            Response response = new Response(status, headers, material);
            response.bodyFailure = FailureKind.TRANSPORT;
            return response;
        }

        Response update(String method, String path, byte[] payload) throws RequestFailure, InterruptedException {
            try {
                return sendRepeatable(method, config.baseUrl + path, payload);
            } catch (RequestFailure failure) {
                throw RequestFailure.retry(failure.kind, failure.delay);
            }
        }

        private Response sendRepeatable(String method, String target, byte[] payload)
                throws RequestFailure, InterruptedException {
            Response first = send(material, method, target, payload);
            if (first.status != 401 || !refreshRejectedCredential()) return first;
            return send(material, method, target, payload);
        }

        boolean refreshRejectedCredential() throws InterruptedException {
            if (!(credentials instanceof RejectedCredentialRefreshingProvider)) return false;
            GitHubCredentials next;
            try {
                next = Credentials.resolveCredentialAfterRejection(credentials, call, refresh);
            } catch (IOException | RuntimeException unavailable) {
                return false;
            }
            if (!valid(next) || !next.authMethod.equals(material.authMethod)) return false;
            material = next;
            return true;
        }
    }

    private ProviderHttpRequest.Builder request(GitHubCredentials material, String method, String target, byte[] payload) {
        ProviderHttpRequest.Builder request = ProviderHttpRequest.newBuilder(method, target)
                .header("Accept", "application/vnd.github+json")
                .header("Authorization", "Bearer " + material.accessToken.reveal())
                .header("User-Agent", "superdurable-dex-github-connector/0.1")
                .header("X-Github-Api-Version", config.apiVersion);
        if (payload != null) request.header("Content-Type", "application/json").body(payload);
        return request;
    }

    private Response send(GitHubCredentials material, String method, String target, byte[] payload)
            throws RequestFailure {
        ProviderHttpRequest request = request(material, method, target, payload).build();
        FailureKind transport = payload == null ? FailureKind.AVAILABILITY : FailureKind.TRANSPORT;
        Response response;
        try {
            response = capture(requests.send(request), material, transport);
        } catch (IOException | AddressRefusalException unavailable) {
            throw RequestFailure.retry(transport, Duration.ZERO);
        }
        if (response.bodyFailure == FailureKind.RESPONSE_TOO_LARGE)
            throw new RequestFailure("invalidResponse", FailureKind.RESPONSE_TOO_LARGE, response.receipt());
        if (response.bodyFailure == FailureKind.PROTOCOL) throw RequestFailure.malformed(response.receipt());
        if (response.bodyFailure != null) throw RequestFailure.retry(response.bodyFailure, Duration.ZERO);
        return response;
    }

    private Response capture(ProviderHttpResponse incoming, GitHubCredentials material, FailureKind transport) {
        Response response = new Response(incoming.getStatusCode(), incoming.getHeaders(), material);
        try (ProviderHttpResponse owned = incoming) {
            response.body = owned.readBoundedBody(config.maxResponseBytes);
            if (response.isSuccess() && (material.reflects(new String(response.body, StandardCharsets.UTF_8))
                    || reflects(response.tryJson(), material))) response.bodyFailure = FailureKind.PROTOCOL;
        } catch (BodyTooLargeException large) {
            response.bodyFailure = FailureKind.RESPONSE_TOO_LARGE;
        } catch (IOException unavailable) {
            response.bodyFailure = transport;
        }
        if (response.bodyFailure != null) {
            response.body = new byte[0];
            response.document = null;
        }
        return response;
    }

    void classify(Response response, Receipt receipt) throws RequestFailure {
        if (response.isSuccess()) return;
        boolean depleted = "0".equals(response.header("X-RateLimit-Remaining"));
        String retryAfter = response.header("Retry-After");
        if (response.status == 429 || response.status == 403 && (depleted || !retryAfter.isEmpty()
                || response.tryJson().path("message").asText().toLowerCase(Locale.ROOT).contains("rate limit"))) {
            throw RequestFailure.retry(FailureKind.RATE_LIMIT, rateLimitDelay(response, retryAfter, depleted));
        }
        if (response.status >= 500) throw RequestFailure.retry(FailureKind.AVAILABILITY, Duration.ZERO);
        switch (response.status) {
            case 401: throw new RequestFailure("authorizationRevoked", FailureKind.AUTHENTICATION, receipt);
            case 403: throw new RequestFailure("insufficientScope", FailureKind.AUTHORIZATION, receipt);
            case 404: throw new RequestFailure("notFound", FailureKind.NOT_FOUND, receipt);
            default: throw new RequestFailure("providerRejected", FailureKind.PROVIDER_REJECTION, receipt);
        }
    }

    private Duration rateLimitDelay(Response response, String retryAfter, boolean depleted) {
        try {
            long seconds = Long.parseLong(retryAfter);
            if (seconds > 0) return Duration.ofSeconds(seconds);
        } catch (NumberFormatException ignored) {
            // GitHub sends delta seconds or a reset epoch.
        }
        if (depleted) {
            try {
                Duration delay = Duration.between(now.get(), Instant.ofEpochSecond(Long.parseLong(response.header("X-RateLimit-Reset"))));
                if (!delay.isNegative() && !delay.isZero()) return delay;
            } catch (DateTimeException | NumberFormatException ignored) {
                // A malformed reset falls back to the secondary-limit delay.
            }
        }
        return Duration.ofMinutes(1);
    }

    static QueryDefinition definition(String operation) {
        try {
            QueryDefinition definition = JSON.treeToValue(DEFINITIONS.required(operation), QueryDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid GitHub operation definition", invalid);
        }
    }

    static MutationDefinition mutationDefinition(String operation) {
        try {
            MutationDefinition definition = JSON.treeToValue(DEFINITIONS.required(operation), MutationDefinition.class);
            definition.validate();
            return definition;
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid GitHub mutation definition", invalid);
        }
    }

    static boolean isMethod(String method) {
        return method.isEmpty() || PUBLIC_METHOD.equals(method) || REPOSITORY_METHOD.equals(method)
                || PROJECTS_METHOD.equals(method);
    }

    /** Reports whether the method grants repo, which the issue writes require. */
    static boolean canWriteIssues(String method) {
        return REPOSITORY_METHOD.equals(method) || PROJECTS_METHOD.equals(method);
    }

    private static boolean valid(GitHubCredentials material) {
        return material != null && ProviderHttp.isHeaderSafeCredential(material.accessToken.reveal());
    }

    private static boolean reflects(JsonNode document, GitHubCredentials material) {
        Deque<JsonNode> pending = new ArrayDeque<>();
        pending.push(document);
        while (!pending.isEmpty()) {
            JsonNode node = pending.pop();
            if (node.isTextual() && material.reflects(node.textValue())) return true;
            Iterator<String> fields = node.fieldNames();
            while (fields.hasNext()) if (material.reflects(fields.next())) return true;
            if (node.isContainerNode()) node.forEach(pending::push);
        }
        return false;
    }

    private static JsonNode resource(String name) {
        try (InputStream stream = GitHubClient.class.getResourceAsStream("/META-INF/dex-connectors/github/" + name)) {
            return JSON.readTree(Objects.requireNonNull(stream));
        } catch (IOException invalid) {
            throw new IllegalStateException("Invalid GitHub package metadata", invalid);
        }
    }

    static final class Response {
        final int status;
        final ProviderHttpHeaders headers;
        final String requestId;
        byte[] body = new byte[0];
        FailureKind bodyFailure;
        private JsonNode document;

        Response(int status, ProviderHttpHeaders headers, GitHubCredentials credentials) {
            this.status = status;
            this.headers = headers;
            String safeId = "";
            for (String name : Arrays.asList("X-GitHub-Request-Id", "X-Request-Id")) {
                String candidate = header(name).trim();
                if (candidate.matches("[A-Za-z0-9._:/-]{1,128}") && !credentials.reflects(candidate)) {
                    safeId = candidate;
                    break;
                }
            }
            requestId = safeId;
        }

        boolean isSuccess() { return status >= 200 && status < 300; }

        String header(String name) {
            String value = headers.first(name);
            return value == null ? "" : value;
        }

        Receipt receipt() {
            return Receipt.newBuilder().providerRequestId(requestId).build();
        }

        void requirePublicScopes(Receipt receipt) throws RequestFailure {
            requireScopes(PUBLIC_SCOPES, receipt);
        }

        private void requireScopes(Set<String> expected, Receipt receipt) throws RequestFailure {
            Set<String> granted = new HashSet<>();
            for (String token : header("X-OAuth-Scopes").split(",")) {
                String scope = token.trim();
                if (!scope.isEmpty()) granted.add(scope);
            }
            if (!expected.equals(granted))
                throw new RequestFailure("insufficientScope", FailureKind.AUTHORIZATION, receipt);
        }

        JsonNode tryJson() {
            if (document != null) return document;
            try {
                JsonNode value = JSON.readTree(body);
                document = value == null ? JSON.missingNode() : value;
            } catch (IOException invalid) {
                document = JSON.missingNode();
            }
            return document;
        }
    }

    static final class RequestFailure extends Exception {
        private static final long serialVersionUID = 1L;
        final String branch;
        final FailureKind kind;
        final Receipt receipt;
        final Duration delay;

        RequestFailure(String branch, FailureKind kind, Receipt receipt) {
            this(branch, kind, receipt, Duration.ZERO);
        }

        private RequestFailure(String branch, FailureKind kind, Receipt receipt, Duration delay) {
            this.branch = branch;
            this.kind = kind;
            this.receipt = receipt;
            this.delay = delay;
        }

        <O> MutationAttempt<O> mutation(String operation, O requested) {
            Failure failure = new Failure(kind, ID, operation, "GitHub issue write did not complete");
            return branch.isEmpty() ? MutationAttempt.retry(failure, delay)
                    : MutationAttempt.branch(branch, requested, receipt, failure);
        }

        static RequestFailure invalidInput() {
            return new RequestFailure("defect", FailureKind.VALIDATION, Receipt.empty());
        }

        static RequestFailure malformed(Receipt receipt) {
            return new RequestFailure("invalidResponse", FailureKind.PROTOCOL, receipt);
        }

        static RequestFailure retry(FailureKind kind, Duration delay) {
            return new RequestFailure("", kind, Receipt.empty(), delay);
        }
    }
}
