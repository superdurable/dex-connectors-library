// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.metaadsinsights;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;
import java.util.Arrays;

/** Serve the read-only Meta Ads Insights queries on the named meta-ads-insights connection. */
public final class MetaAdsInsightsWorker {
    private MetaAdsInsightsWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(MetaAdsInsightsClient.fromProject(storage.load(), MetaAdsExampleQueries.CONNECTION_NAME));
        }
    }

    private static void serve(MetaAdsInsightsClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new GetAdFlow(client.getAd()),
                                new ListAdsFlow(client.listAds()),
                                new ListAdSetsFlow(client.listAdSets()),
                                new ListCampaignsFlow(client.listCampaigns()),
                                new GetInsightsFlow(client.getInsights())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("meta-ads-insights-blobs").toString(),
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
