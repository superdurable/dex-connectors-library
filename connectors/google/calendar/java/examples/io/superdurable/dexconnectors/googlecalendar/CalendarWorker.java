// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import java.nio.file.Files;
import java.util.List;

/** Run the Google Calendar event and availability examples on the configured Dex server. */
public final class CalendarWorker {
  private CalendarWorker() {}

  /** Start a Worker with the named Dex project connection. */
  public static void main(String[] args) throws Exception {
    String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
    try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
      serve(CalendarClient.fromProject(storage.load(), CalendarExampleOperations.CONNECTION_NAME), address);
    }
  }

  private static void serve(CalendarClient client, String address) throws Exception {
    Registry registry = new Registry(registeredFlows(client));
    try (BlobCache cache = BlobCache.open(new BlobCacheConfig(
             Files.createTempDirectory("calendar-blobs").toString(), 16L << 20));
        Worker worker = new Worker(
            registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
      worker.start();
    }
  }

  static List<Flow<?>> registeredFlows(CalendarClient client) {
    return java.util.Arrays.asList(
        new ListEventsFlow(client.listEvents()),
        new GetEventFlow(client.getEvent()),
        new QueryFreeBusyFlow(client.queryFreeBusy()),
        new CreateEventFlow(client.createEvent()),
        new UpdateEventFlow(client.updateEvent()));
  }
}
