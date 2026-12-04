// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleanalytics;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import io.superdurable.dexconnectors.sdk.*;

import java.nio.file.Files;
import java.util.Arrays;
import java.util.List;

/** Run all three Google Analytics examples on the configured Dex server. */
public final class AnalyticsWorker {
    private AnalyticsWorker() {}

    /** Start a Worker with the named Dex project connection. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            List<Flow<?>> flows =
                    registeredFlows(
                            AnalyticsClient.fromProject(storage.load(), "google-analytics-4"));
            Registry registry = new Registry(flows);
            try (BlobCache cache =
                            BlobCache.open(
                                    new BlobCacheConfig(
                                            Files.createTempDirectory("google-analytics-blobs")
                                                    .toString(),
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

    static List<Flow<?>> registeredFlows(AnalyticsClient client) {
        return Arrays.asList(
                new RunReportFlow(client.runReport()),
                new GetPropertyFlow(client.getProperty()),
                new ListAudiencesFlow(client.listAudiences()),
                new ListPropertiesFlow(client.listProperties()),
                new ListDataStreamsFlow(client.listDataStreams()),
                new RunRealtimeReportFlow(client.runRealtimeReport()));
    }
}
