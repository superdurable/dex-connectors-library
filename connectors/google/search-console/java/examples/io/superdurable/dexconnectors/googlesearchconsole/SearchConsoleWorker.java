// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlesearchconsole;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import io.superdurable.dexconnectors.sdk.*;

import java.nio.file.Files;
import java.util.Arrays;
import java.util.List;

/** Run all six Google Search Console examples on the configured Dex server. */
public final class SearchConsoleWorker {
    private SearchConsoleWorker() {}

    /** Start a Worker with the named Dex project connection. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            List<Flow<?>> flows =
                    registeredFlows(
                            SearchConsoleClient.fromProject(
                                    storage.load(), "google-search-console"));
            Registry registry = new Registry(flows);
            try (BlobCache cache =
                            BlobCache.open(
                                    new BlobCacheConfig(
                                            Files.createTempDirectory("google-search-console-blobs")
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

    static List<Flow<?>> registeredFlows(SearchConsoleClient client) {
        return Arrays.asList(
                new ListSitesFlow(client.listSites()),
                new GetSiteFlow(client.getSite()),
                new QuerySearchAnalyticsFlow(client.querySearchAnalytics()),
                new ListSitemapsFlow(client.listSitemaps()),
                new GetSitemapFlow(client.getSitemap()),
                new InspectURLFlow(client.inspectURL()));
    }
}
