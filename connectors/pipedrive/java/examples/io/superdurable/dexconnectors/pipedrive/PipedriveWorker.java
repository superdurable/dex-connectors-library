// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;

/** Serve Pipedrive record operations through the pipedrive project connection. */
public final class PipedriveWorker {
    private PipedriveWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(PipedriveClient.fromProject(storage.load(), "pipedrive"));
        }
    }

    private static void serve(PipedriveClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry = new Registry(flows(client));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("pipedrive-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    static java.util.List<Flow<?>> flows(PipedriveClient client) {
        return java.util.Arrays.<Flow<?>>asList(
                new GetObjectFlow(client.getObject()),
                new SearchObjectsFlow(client.searchObjects()),
                new ListObjectsFlow(client.listObjects()),
                new CreateObjectFlow(client.createObject()),
                new UpdateObjectFlow(client.updateObject()),
                new UpsertObjectFlow(client.upsertObject()));
    }
}
