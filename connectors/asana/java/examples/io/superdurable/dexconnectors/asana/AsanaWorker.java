// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import io.superdurable.dexconnectors.sdk.trigger.TriggerContext;

import java.nio.file.Files;
import java.util.Arrays;

/** Serve the Asana task operations on the named asana connection. */
public final class AsanaWorker {
    private AsanaWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            if (args.length == 1 && "task-changed".equals(args[0])) {
                TriggerContext context = new TriggerContext();
                Thread shutdown =
                        new Thread(context.getCancellation()::cancel, "asana-task-change-shutdown");
                Runtime.getRuntime().addShutdownHook(shutdown);
                try {
                    TaskChangedFlow.serve(
                            storage.load(),
                            context,
                            Files.createTempDirectory("asana-task-change"));
                } finally {
                    try {
                        Runtime.getRuntime().removeShutdownHook(shutdown);
                    } catch (IllegalStateException shuttingDown) {
                        context.getCancellation().cancel();
                    }
                }
            } else if (args.length == 0) {
                serve(AsanaClient.fromProject(storage.load(), "asana"));
            } else {
                throw new IllegalArgumentException("Expected zero arguments or task-changed");
            }
        }
    }

    private static void serve(AsanaClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new GetTaskFlow(client.getTask()),
                                new ListTasksFlow(client.listTasks()),
                                new UpdateTaskFlow(client.updateTask()),
                                new CreateTaskFlow(client.createTask()),
                                new AddCommentFlow(client.addComment())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("asana-blobs").toString(),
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
