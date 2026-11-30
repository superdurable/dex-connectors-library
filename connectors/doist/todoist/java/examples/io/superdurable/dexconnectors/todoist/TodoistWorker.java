// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import java.nio.file.Files;
import java.util.Arrays;

/** Serve Todoist task operations on the named todoist connection. */
public final class TodoistWorker {
  private TodoistWorker() {}

  /** Start a Worker with the provider connection supplied through its environment. */
  public static void main(String[] args) throws Exception {
    String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
    try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
      serve(TodoistClient.fromProject(storage.load(), "todoist"), address);
    }
  }

  private static void serve(TodoistClient client, String address) throws Exception {
    Registry registry =
        new Registry(
            Arrays.<Flow<?>>asList(
                new GetTaskFlow(client.getTask()),
                new ListTasksFlow(client.listTasks()),
                new CloseTaskFlow(client.closeTask()),
                new ReopenTaskFlow(client.reopenTask()),
                new UpdateTaskContentFlow(client.updateTaskContent()),
                new CreateTaskFlow(client.createTask()),
                new DeleteTaskFlow(client.deleteTask())));
    try (BlobCache cache =
            BlobCache.open(
                new BlobCacheConfig(
                    Files.createTempDirectory("todoist-blobs").toString(), 16L << 20));
        Worker worker =
            new Worker(
                registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
      worker.start();
    }
  }
}
