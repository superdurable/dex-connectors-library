// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import static io.superdurable.dexconnectors.airtable.AirtableEventProject.*;
import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.trigger.*;
import java.nio.file.Path;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.*;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

@Tag("dex-dev")
class RecordChangedFlowTest {
  @TempDir Path directory;

  @Test
  void restartsFromProjectStorageAndCompletesAFlow() throws Exception {
    try (AirtableEventProject provider = new AirtableEventProject()) {
      LoadedProject first = provider.open();
      try (RunningWorker initial = new RunningWorker(first, directory.resolve("initial"))) {
        provider.schema("Updated");
        provider.page("desc", "", 200, "{\"records\":[]}");
        assertEquals(1, committed(first, BINDING, "").getCommitCount());
      }
      LoadedProject reopened = provider.open();
      String recordId = "rec" + UUID.randomUUID().toString().replace("-", "").substring(0, 14);
      String id = "airtable-record-change-" + recordId + "-20261001T121314123456789Z";
      try (RunningWorker running = new RunningWorker(reopened, directory.resolve("restarted"));
          BlobCache cache =
              BlobCache.open(
                  new BlobCacheConfig(directory.resolve("client").toString(), 16L << 20));
          Client client =
              new Client(
                  new Registry(Collections.<Flow<?>>singletonList(new RecordChangedFlow())),
                  cache,
                  new ClientOptions(
                      System.getenv()
                          .getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801")))) {
        provider.schema("Renamed field");
        String at = "2026-10-01T12:13:14.123456789Z";
        String rows =
            "{\"records\":[{\"id\":\""
                + recordId
                + "\",\"createdTime\":\""
                + at
                + "\",\"fields\":{\"Renamed field\":\""
                + at
                + "\"}}]}";
        provider.page("asc", "", 200, rows);
        PollCursorState cursor = committed(reopened, BINDING, at);
        assertEquals(2, cursor.getCommitCount());
        assertEquals(0, cursor.getResetCount());
        provider.page("asc", "", 200, rows);
        FlowResult result = client.waitForFlow(id, Duration.ofSeconds(20));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        RecordChangedEvent output = result.getSingleOutput(RecordChangedEvent.class);
        assertTrue(output.isCreatedRecord);
        assertEquals(recordId, output.record.id);
        assertEquals(at, output.lastModifiedTime.toWire());
        assertTrue(
            reopened
                .triggerInbox(new TriggerInboxKey("airtable", CONNECTION, "recordChanged", BINDING))
                .pending()
                .isEmpty());
      }
    }
  }

  private static final class RunningWorker implements AutoCloseable {
    final TriggerContext context = new TriggerContext();
    final FutureTask<Void> task;

    RunningWorker(LoadedProject project, Path cachePath) {
      task =
          new FutureTask<>(
              () -> {
                RecordChangedFlow.serve(project, context, cachePath);
                return null;
              });
      new Thread(task, "airtable-example-test").start();
    }

    @Override
    public void close() throws Exception {
      context.getCancellation().cancel();
      task.get(30, TimeUnit.SECONDS);
    }
  }
}
