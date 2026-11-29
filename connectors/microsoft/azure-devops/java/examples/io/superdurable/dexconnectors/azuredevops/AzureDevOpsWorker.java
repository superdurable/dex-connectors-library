// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.azuredevops;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;
import java.util.Arrays;

/** Serve the three read-only Azure DevOps queries on the named azure-devops connection. */
public final class AzureDevOpsWorker {
    private AzureDevOpsWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(AzureDevOpsClient.fromProject(storage.load(), "azure-devops"));
        }
    }

    private static void serve(AzureDevOpsClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new GetWorkItemFlow(client.getWorkItem()),
                                new ListProjectsFlow(client.listProjects()),
                                new QueryWorkItemsFlow(client.queryWorkItems())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("azure-devops-blobs").toString(),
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
