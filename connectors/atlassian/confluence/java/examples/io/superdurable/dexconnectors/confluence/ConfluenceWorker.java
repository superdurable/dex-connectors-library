// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import java.nio.file.Files;
import java.util.List;

/** Run the Confluence page examples on the configured Dex server. */
public final class ConfluenceWorker {
  private ConfluenceWorker() {}

  /** Start a Worker with the named Dex project connection. */
  public static void main(String[] args) throws Exception {
    String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
    try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
      List<Flow<?>> flows =
          registeredFlows(ConfluenceClient.fromProject(storage.load(), "confluence"));
      Registry registry = new Registry(flows);
      try (BlobCache cache =
              BlobCache.open(
                  new BlobCacheConfig(
                      Files.createTempDirectory("confluence-blobs").toString(), 16L << 20));
          Worker worker =
              new Worker(
                  registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
        worker.start();
      }
    }
  }

  static List<Flow<?>> registeredFlows(ConfluenceClient client) {
    return java.util.Arrays.asList(
        new SearchPagesFlow(client.searchPages()), new GetPageFlow(client.getPage()),
        new CreatePageFlow(client.createPage()), new UpdatePageFlow(client.updatePage()),
        new AddCommentFlow(client.addComment()));
  }
}
