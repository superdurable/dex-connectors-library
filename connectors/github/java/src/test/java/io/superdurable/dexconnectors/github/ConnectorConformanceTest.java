// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.databind.JsonNode;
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

final class ConnectorConformanceTest extends QueryScenarios {
    static final String FIXTURE = "../../../conformance/connectors/github/scenarios.json";
    static final String ORIGIN = "http://127.0.0.1:12345";
    private static final Set<String> OPERATIONS =
            new HashSet<>(Arrays.asList("getAuthenticatedProfile", "listPublicRepositories", "listReleases",
                    "listMergedPullRequests", "listPullRequestFiles", "listCommits", "listIssues"));

    ConnectorConformanceTest() {
        super(FIXTURE, ORIGIN, GitHubClient.ID, OPERATIONS, "manifest-access-token",
                "getAuthenticatedProfile-defect", "");
    }

    @Override protected boolean includesOperation(String operation) {
        return OPERATIONS.contains(operation);
    }

    @Override protected QueryAttempt<?> invokeScenario(Call call, JsonNode scenario,
            CredentialProvider<SecretString> token, ProviderHttpTransport transport, int limit) throws Exception {
        String name = scenario.required("name").asText();
        CredentialProvider<GitHubCredentials> provider = name.endsWith("-refresh-after-rejection")
                ? new ReplacedCredentials() : request -> credentials(token.resolve(request),
                        name.endsWith("-repository-method") ? GitHubClient.REPOSITORY_METHOD : GitHubClient.PUBLIC_METHOD);
        GitHubConfig config = new GitHubConfig(GitHubClient.JSON.createObjectNode().put("baseUrl", ORIGIN)
                .put("maxResponseBytes", name.endsWith("-oversized") ? 100 : 2 << 20));
        GitHubClient client = new GitHubClient(config, provider, transport, transport,
                () -> Instant.parse("2026-01-02T03:04:05Z"));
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

    static GitHubCredentials credentials(SecretString accessToken) {
        return credentials(accessToken, GitHubClient.PUBLIC_METHOD);
    }

    static GitHubCredentials credentials(SecretString accessToken, String method) {
        return new GitHubCredentials(method, accessToken, new SecretString(""),
                "manifest-client-id", new SecretString("manifest-client-secret"));
    }

    private static final class ReplacedCredentials implements RejectedCredentialRefreshingProvider<GitHubCredentials> {
        @Override public GitHubCredentials resolve(Call call) {
            return credentials(new SecretString("rejected-token"));
        }

        @Override public GitHubCredentials resolveAfterRejection(Call call, CredentialRefreshDriver<GitHubCredentials> driver) {
            return credentials(new SecretString("replacement-token"));
        }
    }
}
