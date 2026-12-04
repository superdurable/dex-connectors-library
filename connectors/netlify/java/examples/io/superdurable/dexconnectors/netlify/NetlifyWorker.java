// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;

/** Serve the site and deploy Flows on the named Netlify connection. */
public final class NetlifyWorker {
    private NetlifyWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(NetlifyClient.fromProject(storage.load(), "netlify"));
        }
    }

    private static void serve(NetlifyClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        java.util.Arrays.<Flow<?>>asList(
                                new ListSitesFlow(client.listSites()),
                                new ListDeploysFlow(client.listDeploys()),
                                new GetSiteFlow(client.getSite()),
                                new GetDeployFlow(client.getDeploy()),
                                new DeleteSiteFlow(client.deleteSite()),
                                new CancelDeployFlow(client.cancelDeploy())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("netlify-blobs").toString(),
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
