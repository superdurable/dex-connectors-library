// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import java.nio.file.Files;
import java.util.List;

/** Run the GitHub examples on the configured Dex server. */
public final class GitHubWorker {
  private GitHubWorker() {}

  /** Start a Worker with the named Dex project connection. */
  public static void main(String[] args) throws Exception {
    String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
    try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
      serve(GitHubClient.fromProject(storage.load(), GitHubExampleOperations.CONNECTION_NAME), address);
    }
  }

  private static void serve(GitHubClient client, String address) throws Exception {
    Registry registry = new Registry(registeredFlows(client));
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
        new ListReleasesFlow(client.listReleases()));
  }
}
