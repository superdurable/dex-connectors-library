// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;

/** Serve the four Mixpanel example Flows on the named mixpanel connection. */
public final class MixpanelWorker {
    private MixpanelWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(MixpanelClient.fromProject(storage.load(), "mixpanel"));
        }
    }

    private static void serve(MixpanelClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        java.util.Arrays.<Flow<?>>asList(
                                new TrackEventFlow(client.trackEvent()),
                                new ExportEventsFlow(client.exportEvents()),
                                new QueryProfilesFlow(client.queryProfiles()),
                                new ListSavedCohortsFlow(client.listSavedCohorts())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("mixpanel-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }
}
