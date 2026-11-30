// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.youzan;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import java.nio.file.Files;
import java.util.Arrays;

/** Serve the read-only Youzan query on the named youzan connection. */
public final class YouzanWorker {
  private YouzanWorker() {}

  /** Start a Worker with the provider connection supplied through its environment. */
  public static void main(String[] args) throws Exception {
    String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
    try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
      serve(YouzanClient.fromProject(storage.load(), "youzan"), address);
    }
  }

  private static void serve(YouzanClient client, String address) throws Exception {
    Registry registry =
        new Registry(Arrays.<Flow<?>>asList(new GetShopBasicFlow(client.getShopBasic())));
    try (BlobCache cache =
            BlobCache.open(
                new BlobCacheConfig(
                    Files.createTempDirectory("youzan-blobs").toString(), 16L << 20));
        Worker worker =
            new Worker(
                registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
      worker.start();
    }
  }
}
