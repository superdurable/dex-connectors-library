// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;
import java.util.Arrays;

/** Serve the read-only Contentful queries on the named contentful connection. */
public final class ContentfulWorker {
    private ContentfulWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(ContentfulClient.fromProject(storage.load(), "contentful"));
        }
    }

    private static void serve(ContentfulClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new GetEntryFlow(client.getEntry()),
                                new ListEntriesFlow(client.listEntries()),
                                new GetAssetFlow(client.getAsset()),
                                new ListAssetsFlow(client.listAssets()),
                                new GetContentTypeFlow(client.getContentType()),
                                new ListContentTypesFlow(client.listContentTypes()),
                                new GetSpaceFlow(client.getSpace()),
                                new ListLocalesFlow(client.listLocales())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("contentful-blobs").toString(),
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
