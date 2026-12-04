// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import java.nio.file.Files;
import java.util.Arrays;

/** Serve the Gemini File Search queries on the gemini-api connection. */
public final class GeminiWorker {
  private GeminiWorker() {}

  /** Start a Worker with the provider connection supplied through its environment. */
  public static void main(String[] args) throws Exception {
    String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
    try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
      serve(GeminiClient.fromProject(storage.load(), "gemini-api"), address);
    }
  }

  private static void serve(GeminiClient client, String address) throws Exception {
    Registry registry =
        new Registry(
            Arrays.<Flow<?>>asList(
                new ListFileSearchStoresFlow(client),
                new GetFileSearchStoreFlow(client),
                new TemporaryStoreFlow(client),
                new GenerateSummaryFlow(client)));

    try (BlobCache cache =
            BlobCache.open(
                new BlobCacheConfig(
                    Files.createTempDirectory("gemini-blobs").toString(), 16L << 20));
        Worker worker =
            new Worker(
                registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
      worker.start();
    }
  }
}
