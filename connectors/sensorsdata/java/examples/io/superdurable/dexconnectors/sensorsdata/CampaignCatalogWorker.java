// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sensorsdata;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sensorsdata.CampaignCatalog.*;

import java.nio.file.Files;
import java.util.Collections;

/** Serves the campaign catalog Flow with the static sensorsdata connection. */
public final class CampaignCatalogWorker {
    private CampaignCatalogWorker() {}

    /** Start a Worker using the named Dex project connection. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(
                    new CampaignCatalogFlow(
                            CampaignCatalog.fromProject(storage.load(), "sensorsdata")),
                    address);
        }
    }

    private static void serve(CampaignCatalogFlow flow, String address) throws Exception {
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("campaign-blobs").toString(),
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
