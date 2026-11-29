// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;
import java.util.Arrays;

/** Serve the read-only Chargebee queries on the named chargebee connection. */
public final class ChargebeeWorker {
    private ChargebeeWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(ChargebeeClient.fromProject(storage.load(), "chargebee"));
        }
    }

    private static void serve(ChargebeeClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new GetSubscriptionFlow(client.getSubscription()),
                                new ListSubscriptionsFlow(client.listSubscriptions()),
                                new GetCustomerFlow(client.getCustomer()),
                                new ListCustomersFlow(client.listCustomers()),
                                new GetInvoiceFlow(client.getInvoice()),
                                new ListInvoicesFlow(client.listInvoices()),
                                new GetEventFlow(client.getEvent()),
                                new ListEventsFlow(client.listEvents())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("chargebee-blobs").toString(),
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
