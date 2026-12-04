// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;

/** Serve Hootsuite operations through the hootsuite project connection. */
public final class HootsuiteWorker {
    private HootsuiteWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(HootsuiteClient.fromProject(storage.load(), "hootsuite"));
        }
    }

    private static void serve(HootsuiteClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry = new Registry(flows(client));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("hootsuite-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    static java.util.List<Flow<?>> flows(HootsuiteClient client) {
        return java.util.Arrays.<Flow<?>>asList(
                new GetMessageFlow(client.getMessage()),
                new ListScheduledPostsFlow(client.listScheduledPosts()),
                new ListSocialProfilesFlow(client.listSocialProfiles()),
                new DeleteMessageFlow(client.deleteMessage()),
                new SchedulePostFlow(client.schedulePost()));
    }
}
