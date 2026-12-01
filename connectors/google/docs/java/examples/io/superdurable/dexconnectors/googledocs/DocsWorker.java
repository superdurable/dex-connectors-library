// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googledocs;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import io.superdurable.dexconnectors.sdk.*;
import java.nio.file.Files;
import java.util.List;

/** Run the Google Docs read and edit examples on the configured Dex server. */
public final class DocsWorker {
  private DocsWorker() {}

  /** Start a Worker with the named Dex project connection. */
  public static void main(String[] args) throws Exception {
    String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
    try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
      List<Flow<?>> flows =
          registeredFlows(DocsClient.fromProject(storage.load(), "google-docs-policies"));
      Registry registry = new Registry(flows);
      try (BlobCache cache =
              BlobCache.open(
                  new BlobCacheConfig(
                      Files.createTempDirectory("docs-blobs").toString(), 16L << 20));
          Worker worker =
              new Worker(
                  registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
        worker.start();
      }
    }
  }

  static List<Flow<?>> registeredFlows(DocsClient client) {
    return java.util.Arrays.asList(
        new GetDocumentTextFlow(client.getDocumentText()),
        new AppendTextFlow(client.appendText()),
        new CreateDocumentFlow(client.createDocument()),
        new ReplaceDocumentTextFlow(client.replaceDocumentText()));
  }
}
