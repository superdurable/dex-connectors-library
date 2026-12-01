// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;

/** Serve Freshdesk ticket operations through the freshdesk project connection. */
public final class FreshdeskWorker {
    private FreshdeskWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(FreshdeskClient.fromProject(storage.load(), "freshdesk"));
        }
    }

    private static void serve(FreshdeskClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry = new Registry(flows(client));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("freshdesk-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    static java.util.List<Flow<?>> flows(FreshdeskClient client) {
        return java.util.Arrays.<Flow<?>>asList(
                new GetTicketFlow(client.getTicket()),
                new SearchTicketsFlow(client.searchTickets()),
                new CreateTicketFlow(client.createTicket()),
                new UpdateTicketFlow(client.updateTicket()),
                new AddNoteFlow(client.addNote()));
    }
}
