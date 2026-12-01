// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import io.superdurable.dex.BlobCache;
import io.superdurable.dex.BlobCacheConfig;
import io.superdurable.dex.Registry;
import io.superdurable.dex.Worker;
import io.superdurable.dex.WorkerOptions;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import java.nio.file.Files;
import java.util.Arrays;

/** Runs the Notion example Flows on a configured Dex server. */
public final class NotionWorker {
    private NotionWorker() {}

    /** Open the static connection and start a Worker. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            NotionClient client = NotionClient.fromProject(storage.load(), NotionExampleOperations.CONNECTION_NAME);
            Registry registry = new Registry(Arrays.asList(new SearchFlow(client.search()),
                    new QueryDatabaseFlow(client.queryDatabase()), new GetPageFlow(client.getPage()),
                    new UpdatePagePropertiesFlow(client.updatePageProperties()), new CreatePageFlow(client.createPage())));
            try (BlobCache cache = BlobCache.open(new BlobCacheConfig(
                         Files.createTempDirectory("notion-blobs").toString(), 16L << 20));
                    Worker worker = new Worker(registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
                worker.start();
            }
        }
    }
}
