// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wecom;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;

/** Serve one of the two WeCom sender Flows on its named connection. */
public final class WeComWorker {
    private WeComWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            if (args.length == 0)
                serve(
                        new SendGroupRobotMessageFlow(
                                WeComClient.fromProject(storage.load(), "wecom-robot")
                                        .sendGroupRobotMessage()));
            else if (args.length == 1 && args[0].equals("application"))
                serve(
                        new SendApplicationMessageFlow(
                                WeComClient.fromProject(storage.load(), "wecom-app")
                                        .sendApplicationMessage()));
            else throw new IllegalArgumentException("Expected no arguments or application");
        }
    }

    private static void serve(Flow<?> flow) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry = new Registry(java.util.Collections.singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("wecom-blobs").toString(),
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
