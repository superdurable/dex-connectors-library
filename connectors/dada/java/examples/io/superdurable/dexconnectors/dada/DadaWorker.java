// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dada;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;
import java.nio.file.Files;
import java.util.Collections;
import java.util.Map;
import java.util.Objects;

/** Serve the Dada order-status query on the named dada connection. */
public final class DadaWorker {
  private DadaWorker() {}

  /** Start a Worker with the provider connection supplied through its environment. */
  public static void main(String[] args) throws Exception {
    String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
    DadaClient client = clientFromEnvironment(System.getenv());
    Registry registry =
        new Registry(
            Collections.<Flow<?>>singletonList(
                new QueryOrderStatusFlow(client.queryOrderStatus())));
    try (BlobCache cache =
            BlobCache.open(
                new BlobCacheConfig(
                    Files.createTempDirectory("dada-blobs").toString(), 16L << 20));
        Worker worker =
            new Worker(
                registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
      worker.start();
    }
  }

  static DadaClient clientFromEnvironment(Map<String, String> environment) {
    String endpoint = environment.getOrDefault("DADA_BASE_URL", "");
    return new DadaClient(
        endpoint,
        call ->
            new Credentials(
                Objects.requireNonNull(environment.get("DADA_APP_KEY"), "DADA_APP_KEY is required"),
                new SecretString(
                    Objects.requireNonNull(
                        environment.get("DADA_APP_SECRET"), "DADA_APP_SECRET is required")),
                Objects.requireNonNull(
                    environment.get("DADA_SOURCE_ID"), "DADA_SOURCE_ID is required")));
  }
}
