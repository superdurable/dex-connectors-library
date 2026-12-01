// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webhook;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;

/** Serve the Webhook signed event Flow on the named webhook connection. */
public final class WebhookWorker {
    private WebhookWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            if (args.length == 1 && "request-received".equals(args[0])) {
                String address =
                        System.getenv().getOrDefault("WEBHOOK_BIND_ADDRESS", "127.0.0.1:8842");
                java.net.URI uri = java.net.URI.create("http://" + address);
                com.sun.net.httpserver.HttpServer server =
                        com.sun.net.httpserver.HttpServer.create(
                                new java.net.InetSocketAddress(uri.getHost(), uri.getPort()), 0);
                io.superdurable.dexconnectors.sdk.trigger.TriggerContext context =
                        new io.superdurable.dexconnectors.sdk.trigger.TriggerContext();
                Thread shutdown =
                        new Thread(context.getCancellation()::cancel, "webhook-request-shutdown");
                Runtime.getRuntime().addShutdownHook(shutdown);
                try {
                    RequestReceivedFlow.serve(
                            storage.load(),
                            context,
                            Files.createTempDirectory("webhook-submission"),
                            server);
                } finally {
                    try {
                        Runtime.getRuntime().removeShutdownHook(shutdown);
                    } catch (IllegalStateException exiting) {
                        context.getCancellation().cancel();
                    }
                }
                return;
            }
            serve(WebhookClient.fromProject(storage.load(), "webhook-form"));
        }
    }

    private static void serve(WebhookClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        java.util.Collections.<Flow<?>>singletonList(
                                new SendEventFlow(client.sendEvent())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("webhook-blobs").toString(),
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
