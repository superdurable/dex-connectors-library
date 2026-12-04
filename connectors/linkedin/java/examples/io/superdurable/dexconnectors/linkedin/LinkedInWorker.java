// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import java.nio.file.Files;
import java.util.Arrays;

/** Serve the LinkedIn verified-profile Flow or the profile change Trigger Worker. */
public final class LinkedInWorker {
  private LinkedInWorker() {}

  /** Start a Worker with the provider connection supplied through its environment. */
  public static void main(String[] args) throws Exception {
    String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
    try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
      if (args.length == 1 && args[0].equals("profileChanged")) {
        ProfileChangedFlow.serve(
            storage.load(),
            new io.superdurable.dexconnectors.sdk.trigger.TriggerContext(),
            Files.createTempDirectory("linkedin-profile-change"));
        return;
      }
      serve(LinkedInClient.fromProject(storage.load(), "linkedin-profile"), address);
    }
  }

  private static void serve(LinkedInClient client, String address) throws Exception {
    Registry registry =
        new Registry(
            Arrays.<Flow<?>>asList(
                new GetAuthenticatedProfileFlow(client.getAuthenticatedProfile())));

    try (BlobCache cache =
            BlobCache.open(
                new BlobCacheConfig(
                    Files.createTempDirectory("linkedin-blobs").toString(), 16L << 20));
        Worker worker =
            new Worker(
                registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
      worker.start();
    }
  }
}
