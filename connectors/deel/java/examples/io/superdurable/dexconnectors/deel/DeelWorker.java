// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import java.nio.file.Files;
import java.util.Arrays;

/** Serve the read-only Deel query on the named deel connection. */
public final class DeelWorker {
  private DeelWorker() {}

  /** Start a Worker with the provider connection supplied through its environment. */
  public static void main(String[] args) throws Exception {
    String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
    try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
      serve(DeelClient.fromProject(storage.load(), "deel"), address);
    }
  }

  private static void serve(DeelClient client, String address) throws Exception {
    Registry registry =
        new Registry(
            Arrays.<Flow<?>>asList(
                new GetContractFlow(client.getContract()),
                new ListContractsFlow(client.listContracts())));
    try (BlobCache cache =
            BlobCache.open(
                new BlobCacheConfig(
                    Files.createTempDirectory("deel-blobs").toString(), 16L << 20));
        Worker worker =
            new Worker(
                registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
      worker.start();
    }
  }
}
