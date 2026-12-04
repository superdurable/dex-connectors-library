// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import java.nio.file.Files;
import java.util.List;
import java.util.Collections;

/** Run the GitHub examples on the configured Dex server. */
public final class GitHubWorker {
  private GitHubWorker() {}

  /** Start a Worker with the named Dex project connection. */
  public static void main(String[] args) throws Exception {
    boolean issues = args.length == 1 && "issues".equals(args[0]);
    boolean writes = args.length == 1 && "writes".equals(args[0]);
    if (args.length != 0 && !issues && !writes)
      throw new IllegalArgumentException("Use githubWorker with no arguments, issues, or writes");
    String name = issues ? GitHubExampleOperations.ISSUES_CONNECTION_NAME
        : writes ? GitHubExampleOperations.WRITE_CONNECTION_NAME : GitHubExampleOperations.CONNECTION_NAME;
    String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
    try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
      GitHubClient client = GitHubClient.fromProject(storage.load(), name);
      serve(issues ? registeredIssueFlows(client) : writes ? registeredWriteFlows(client) : registeredFlows(client), address);
    }
  }

  private static void serve(List<Flow<?>> flows, String address) throws Exception {
    Registry registry = new Registry(flows);
    try (BlobCache cache = BlobCache.open(new BlobCacheConfig(
             Files.createTempDirectory("github-blobs").toString(), 16L << 20));
        Worker worker = new Worker(
            registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
      worker.start();
    }
  }

  static List<Flow<?>> registeredFlows(GitHubClient client) {
    return java.util.Arrays.asList(
        new GetAuthenticatedProfileFlow(client.getAuthenticatedProfile()),
        new ListPublicRepositoriesFlow(client.listPublicRepositories()),
        new ListReleasesFlow(client.listReleases()),
        new ListMergedPullRequestsFlow(client.listMergedPullRequests()),
        new ListPullRequestFilesFlow(client.listPullRequestFiles()),
        new ListCommitsFlow(client.listCommits()));
  }

  static List<Flow<?>> registeredIssueFlows(GitHubClient client) {
    return Collections.singletonList(new ListIssuesFlow(client.listIssues()));
  }

  static List<Flow<?>> registeredWriteFlows(GitHubClient client) {
    return java.util.Arrays.asList(
        new SetIssueStateFlow(client.setIssueState()),
        new ReplaceIssueLabelsFlow(client.replaceIssueLabels()),
        new CreateIssueFlow(client.createIssue()),
        new CreateIssueCommentFlow(client.createIssueComment()));
  }
}
