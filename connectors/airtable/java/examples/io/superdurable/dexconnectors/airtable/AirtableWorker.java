// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import java.nio.file.Files;
import java.util.Arrays;

/** Serve the Airtable record query on the named airtable connection. */
public final class AirtableWorker {
  private AirtableWorker() {}

  /** Start a Worker with the provider connection supplied through its environment. */
  public static void main(String[] args) throws Exception {
    String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
    try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
      if (args.length == 1 && "record-changed".equals(args[0])) {
        io.superdurable.dexconnectors.sdk.trigger.TriggerContext context =
            new io.superdurable.dexconnectors.sdk.trigger.TriggerContext();
        Thread shutdown =
            new Thread(context.getCancellation()::cancel, "airtable-record-change-shutdown");
        Runtime.getRuntime().addShutdownHook(shutdown);
        try {
          RecordChangedFlow.serve(
              storage.load(), context, Files.createTempDirectory("airtable-record-change"));
        } finally {
          try {
            Runtime.getRuntime().removeShutdownHook(shutdown);
          } catch (IllegalStateException exiting) {
            context.getCancellation().cancel();
          }
        }
        return;
      }
      serve(AirtableClient.fromProject(storage.load(), "airtable"), address);
    }
  }

  private static void serve(AirtableClient client, String address) throws Exception {
    Registry registry =
        new Registry(
            Arrays.<Flow<?>>asList(
                new GetRecordFlow(client.getRecord()),
                new ListRecordsFlow(client.listRecords()),
                new DeleteRecordFlow(client.deleteRecord()),
                new UpdateRecordsFlow(client.updateRecords()),
                new UpsertRecordsFlow(client.upsertRecords()),
                new CreateRecordFlow(client.createRecord())));

    try (BlobCache cache =
            BlobCache.open(
                new BlobCacheConfig(
                    Files.createTempDirectory("airtable-blobs").toString(), 16L << 20));
        Worker worker =
            new Worker(
                registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
      worker.start();
    }
  }
}
