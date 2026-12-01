// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;

/** Serve Trello card operations through the trello project connection. */
public final class TrelloWorker {
    private TrelloWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(TrelloClient.fromProject(storage.load(), "trello"));
        }
    }

    private static void serve(TrelloClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry = new Registry(flows(client));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("trello-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    static java.util.List<Flow<?>> flows(TrelloClient client) {
        return java.util.Arrays.<Flow<?>>asList(
                new GetCardFlow(client.getCard()),
                new ListCardsFlow(client.listCards()),
                new CreateCardFlow(client.createCard()),
                new UpdateCardFlow(client.updateCard()),
                new AddCommentFlow(client.addComment()));
    }
}
