// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;

/** Serve all seven Pinterest Queries through the pinterest project connection. */
public final class PinterestWorker {
    private PinterestWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(PinterestClient.fromProject(storage.load(), "pinterest"));
        }
    }

    private static void serve(PinterestClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry = new Registry(flows(client));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("pinterest-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    static java.util.List<Flow<?>> flows(PinterestClient client) {
        return java.util.Arrays.<Flow<?>>asList(
                new GetBoardFlow(client.getBoard()),
                new GetPinFlow(client.getPin()),
                new ListBoardsFlow(client.listBoards()),
                new ListBoardPinsFlow(client.listBoardPins()),
                new ListBoardSectionsFlow(client.listBoardSections()),
                new ListBoardSectionPinsFlow(client.listBoardSectionPins()),
                new ListPinsFlow(client.listPins()));
    }
}
