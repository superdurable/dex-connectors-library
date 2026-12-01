// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CredentialProvider;
import io.superdurable.dexconnectors.sdk.Credentials;
import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryDefinition;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.RejectedCredentialRefreshingProvider;
import io.superdurable.dexconnectors.sdk.oauthtoken.ManifestCredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionConfiguration;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionKey;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.projectconfig.RefreshingProjectCredentialProvider;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressPolicy;
import io.superdurable.dexconnectors.sdk.providerhttp.BodyTooLargeException;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpClient;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpHeaders;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpRequest;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;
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
    static final ObjectMapper JSON = new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
    private static final JsonNode DEFINITIONS = resource("operation-definitions.json");
    private static final JsonNode AUTHORIZATION = resource("refresh-authorization.json");
    private static final Duration TOKEN_TIMEOUT = Duration.ofSeconds(15);
    private static final Set<String> PUBLIC_SCOPES = Collections.unmodifiableSet(
            new HashSet<>(Arrays.asList("read:user", "user:email")));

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

    Session open(Call call) throws ReadFailure, InterruptedException {
        GitHubCredentials material;
        try {
            material = Credentials.resolveCredential(credentials, call, refresh);
        } catch (IOException | IllegalArgumentException unavailable) {
            throw new ReadFailure("defect", FailureKind.AUTHENTICATION, Receipt.empty());
        }
        if (!valid(material)) throw new ReadFailure("defect", FailureKind.AUTHENTICATION, Receipt.empty());
        return new Session(call, material);
    }

    final class Session {
        private final Call call;
        private GitHubCredentials material;

        private Session(Call call, GitHubCredentials material) {
            this.call = call;
            this.material = material;
        }

        void requireIssueScopes(Response response, Receipt receipt) throws ReadFailure {
            if (!isMethod(material.authMethod)) {
                throw new ReadFailure("insufficientScope", FailureKind.AUTHORIZATION, receipt);
            }
            response.requireScopes(REPOSITORY_METHOD.equals(material.authMethod)
                    ? Collections.singleton("repo") : PUBLIC_SCOPES, receipt);
        }

        Response get(String path, Map<String, List<String>> parameters) throws ReadFailure, InterruptedException {
            String encoded = ProviderHttp.encodeQueryValues(parameters);
            String target = config.baseUrl + path + (encoded.isEmpty() ? "" : "?" + encoded);
            Response first = send(material, target);
            if (first.status != 401 || !(credentials instanceof RejectedCredentialRefreshingProvider)) return first;
            GitHubCredentials next;
            try {
                next = Credentials.resolveCredentialAfterRejection(credentials, call, refresh);
            } catch (IOException | IllegalArgumentException unavailable) {
                return first;
            }
            if (!valid(next) || !next.authMethod.equals(material.authMethod)) return first;
            material = next;
            return send(material, target);
        }
    }

    private Response send(GitHubCredentials material, String target) throws ReadFailure {
        ProviderHttpRequest request = ProviderHttpRequest.newBuilder("GET", target)
                .header("Accept", "application/vnd.github+json")
                .header("Authorization", "Bearer " + material.accessToken.reveal())
                .header("User-Agent", "superdurable-dex-github-connector/0.1")
                .header("X-Github-Api-Version", config.apiVersion).build();
        try (ProviderHttpResponse incoming = requests.send(request)) {
            Response response = new Response(incoming.getStatusCode(), incoming.getHeaders(), material);
            byte[] body;
            try {
                body = incoming.readBoundedBody(config.maxResponseBytes);
            } catch (BodyTooLargeException large) {
                throw new ReadFailure("invalidResponse", FailureKind.RESPONSE_TOO_LARGE, response.receipt());
            }
            response.body = body;
            if (response.isSuccess() && (material.reflects(new String(body, StandardCharsets.UTF_8))
                    || reflects(response.tryJson(), material))) {
                throw ReadFailure.malformed(response.receipt());
            }
            return response;
        } catch (IOException unavailable) {
            throw ReadFailure.retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    void classify(Response response, Receipt receipt) throws ReadFailure {
        if (response.isSuccess()) return;
        boolean depleted = "0".equals(response.header("X-RateLimit-Remaining"));
        String retryAfter = response.header("Retry-After");
        if (response.status == 429 || response.status == 403 && (depleted || !retryAfter.isEmpty()
                || response.tryJson().path("message").asText().toLowerCase(Locale.ROOT).contains("rate limit"))) {
            throw ReadFailure.retry(FailureKind.RATE_LIMIT, rateLimitDelay(response, retryAfter, depleted));
        }
        if (response.status >= 500) throw ReadFailure.retry(FailureKind.AVAILABILITY, Duration.ZERO);
        switch (response.status) {
            case 401: throw new ReadFailure("authorizationRevoked", FailureKind.AUTHENTICATION, receipt);
            case 403: throw new ReadFailure("insufficientScope", FailureKind.AUTHORIZATION, receipt);
            case 404: throw new ReadFailure("notFound", FailureKind.NOT_FOUND, receipt);
            default: throw new ReadFailure("providerRejected", FailureKind.PROVIDER_REJECTION, receipt);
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

    static boolean isMethod(String method) {
        return method.isEmpty() || PUBLIC_METHOD.equals(method) || REPOSITORY_METHOD.equals(method);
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

        void requirePublicScopes(Receipt receipt) throws ReadFailure {
            requireScopes(PUBLIC_SCOPES, receipt);
        }

        private void requireScopes(Set<String> expected, Receipt receipt) throws ReadFailure {
            Set<String> granted = new HashSet<>();
            for (String token : header("X-OAuth-Scopes").split(",")) {
                String scope = token.trim();
                if (!scope.isEmpty()) granted.add(scope);
            }
            if (!expected.equals(granted))
                throw new ReadFailure("insufficientScope", FailureKind.AUTHORIZATION, receipt);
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

    static final class ReadFailure extends Exception {
        private static final long serialVersionUID = 1L;
        final String branch;
        final FailureKind kind;
        final Receipt receipt;
        final Duration delay;

        ReadFailure(String branch, FailureKind kind, Receipt receipt) {
            this(branch, kind, receipt, Duration.ZERO);
        }

        private ReadFailure(String branch, FailureKind kind, Receipt receipt, Duration delay) {
            this.branch = branch;
            this.kind = kind;
            this.receipt = receipt;
            this.delay = delay;
        }

        static ReadFailure invalidInput() {
            return new ReadFailure("defect", FailureKind.VALIDATION, Receipt.empty());
        }

        static ReadFailure malformed(Receipt receipt) {
            return new ReadFailure("invalidResponse", FailureKind.PROTOCOL, receipt);
        }

        static ReadFailure retry(FailureKind kind, Duration delay) {
            return new ReadFailure("", kind, Receipt.empty(), delay);
        }
    }
}
