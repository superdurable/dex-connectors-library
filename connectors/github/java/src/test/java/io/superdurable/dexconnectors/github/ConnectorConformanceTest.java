// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.MutationScenarios;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CredentialProvider;
import io.superdurable.dexconnectors.sdk.CredentialRefreshDriver;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.RejectedCredentialRefreshingProvider;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;
import java.time.Instant;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Set;
import java.util.function.IntSupplier;

final class ConnectorConformanceTest extends QueryScenarios {
    static final String FIXTURE = "../../../conformance/connectors/github/scenarios.json";
    static final String ORIGIN = "http://127.0.0.1:12345";
    private static final Set<String> OPERATIONS =
            new HashSet<>(Arrays.asList("getAuthenticatedProfile", "listPublicRepositories", "listReleases",
                    "listMergedPullRequests", "listPullRequestFiles", "listCommits", "listIssues",
                    "setIssueState", "replaceIssueLabels", "createIssue", "createIssueComment"));

    ConnectorConformanceTest() {
        super(FIXTURE, ORIGIN, GitHubClient.ID, OPERATIONS, "manifest-access-token",
                "getAuthenticatedProfile-defect", "");
    }

    @Override protected boolean includesOperation(String operation) {
        return OPERATIONS.contains(operation);
    }

    @Override protected QueryAttempt<?> invokeScenario(Call call, JsonNode scenario,
            CredentialProvider<SecretString> token, ProviderHttpTransport transport, int limit) throws Exception {
        GitHubClient client = client(scenario, token, transport, false);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getAuthenticatedProfile":
                return client.getAuthenticatedProfile().invoke(call, new GetAuthenticatedProfileInput());
            case "listPublicRepositories":
                return client.listPublicRepositories().invoke(call, GitHubClient.JSON.treeToValue(input, ListPublicRepositoriesInput.class));
            case "listReleases":
                return client.listReleases().invoke(call, GitHubClient.JSON.treeToValue(input, ListReleasesInput.class));
            case "listMergedPullRequests":
                return client.listMergedPullRequests().invoke(call, GitHubClient.JSON.treeToValue(input, ListMergedPullRequestsInput.class));
            case "listPullRequestFiles":
                return client.listPullRequestFiles().invoke(call, GitHubClient.JSON.treeToValue(input, ListPullRequestFilesInput.class));
            case "listCommits":
                return client.listCommits().invoke(call, GitHubClient.JSON.treeToValue(input, ListCommitsInput.class));
            case "listIssues":
                return client.listIssues().invoke(call, GitHubClient.JSON.treeToValue(input, ListIssuesInput.class));
            default:
                throw new IllegalArgumentException("Unknown GitHub query");
        }
    }

    @Override protected boolean replayMutation(Call call, JsonNode scenario,
            CredentialProvider<SecretString> token, ProviderHttpTransport transport,
            IntSupplier attempted, IntSupplier sent) throws Exception {
        String operation = scenario.required("operation").asText();
        if ("setIssueState".equals(operation)) {
            GitHubClient client = client(scenario, token, transport, true);
            MutationScenarios.replay(client.setIssueState(), call,
                    GitHubClient.JSON.treeToValue(scenario.required("input"), SetIssueStateInput.class), scenario, attempted, sent);
            return true;
        }
        if ("replaceIssueLabels".equals(operation)) {
            GitHubClient client = client(scenario, token, transport, true);
            MutationScenarios.replay(client.replaceIssueLabels(), call,
                    GitHubClient.JSON.treeToValue(scenario.required("input"), ReplaceIssueLabelsInput.class), scenario, attempted, sent);
            return true;
        }
        if ("createIssueComment".equals(operation)) {
            GitHubClient client = client(scenario, token, transport, true);
            MutationScenarios.replay(client.createIssueComment(), call,
                    GitHubClient.JSON.treeToValue(scenario.required("input"), CreateIssueCommentInput.class), scenario, attempted, sent);
            return true;
        }
        if ("createIssue".equals(operation)) {
            GitHubClient client = client(scenario, token, transport, true);
            MutationScenarios.replay(client.createIssue(), call,
                    GitHubClient.JSON.treeToValue(scenario.required("input"), CreateIssueInput.class), scenario, attempted, sent);
            return true;
        }
        return false;
    }

    private static GitHubClient client(JsonNode scenario, CredentialProvider<SecretString> token,
            ProviderHttpTransport transport, boolean mutation) {
        String name = scenario.required("name").asText();
        String method = name.endsWith("-repository-method") || mutation && !name.endsWith("-public-method")
                ? GitHubClient.REPOSITORY_METHOD : GitHubClient.PUBLIC_METHOD;
        if (name.endsWith("-projects-method")) method = GitHubClient.PROJECTS_METHOD;
        String scenarioMethod = method;
        CredentialProvider<GitHubCredentials> provider = name.endsWith("-refresh-after-rejection")
                ? new ReplacedCredentials(scenarioMethod) : request -> credentials(token.resolve(request), scenarioMethod);
        GitHubConfig config = new GitHubConfig(GitHubClient.JSON.createObjectNode().put("baseUrl", ORIGIN)
                .put("maxResponseBytes", name.endsWith("-oversized") ? 100 : 2 << 20));
        return new GitHubClient(config, provider, transport, transport,
                () -> Instant.parse("2026-01-02T03:04:05Z"));
    }

    static GitHubCredentials credentials(SecretString accessToken) {
        return credentials(accessToken, GitHubClient.PUBLIC_METHOD);
    }

    static GitHubCredentials credentials(SecretString accessToken, String method) {
        return new GitHubCredentials(method, accessToken, new SecretString(""),
                "manifest-client-id", new SecretString("manifest-client-secret"));
    }

    private static final class ReplacedCredentials implements RejectedCredentialRefreshingProvider<GitHubCredentials> {
        private final String method;

        ReplacedCredentials(String method) { this.method = method; }

        @Override public GitHubCredentials resolve(Call call) {
            return credentials(new SecretString("rejected-token"), method);
        }

        @Override public GitHubCredentials resolveAfterRejection(Call call, CredentialRefreshDriver<GitHubCredentials> driver) {
            return credentials(new SecretString("replacement-token"), method);
        }
    }
}
