// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.miro;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;
import java.util.Arrays;

/** Serve the read-only Miro queries on the named miro connection. */
public final class MiroWorker {
    private MiroWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(MiroClient.fromProject(storage.load(), MiroExampleQueries.CONNECTION_NAME));
        }
    }

    private static void serve(MiroClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new GetBoardFlow(client.getBoard()),
                                new ListBoardsFlow(client.listBoards()),
                                new ListBoardItemsFlow(client.listBoardItems()),
                                new GetBoardItemFlow(client.getBoardItem()),
                                new ListBoardMembersFlow(client.listBoardMembers())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("miro-blobs").toString(),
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
