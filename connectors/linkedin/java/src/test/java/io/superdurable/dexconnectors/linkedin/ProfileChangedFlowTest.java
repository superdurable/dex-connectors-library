// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import static io.superdurable.dexconnectors.linkedin.ProfileEventProject.*;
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
class ProfileChangedFlowTest {
  @TempDir Path directory;

  @Test
  void resumesBaselineDeliversChangeAndCompletesTheFlow() throws Exception {
    String subject = UUID.randomUUID().toString();
    byte[] before =
        LinkedInClient.JSON.writeValueAsBytes(
            LinkedInClient.JSON.createObjectNode().put("sub", subject).put("name", "Ada"));
    byte[] after =
        LinkedInClient.JSON.writeValueAsBytes(
            LinkedInClient.JSON.createObjectNode().put("sub", subject).put("name", "Ada King"));
    ProfileCursor seed = ProfileCursor.seed(UserInfoClaims.decode(before));
    String id =
        "linkedin-profile-change-"
            + seed.observe(UserInfoClaims.decode(after), java.time.OffsetDateTime.now())
                .event
                .getId();
    try (ProfileEventProject provider = new ProfileEventProject()) {
      LoadedProject first = provider.open();
      try (RunningWorker initial = new RunningWorker(first, directory.resolve("initial"))) {
        provider.reply(before);
        assertEquals(seed.token(), committed(first, 1).getToken());
      }
      LoadedProject reopened = provider.open();
      try (RunningWorker running = new RunningWorker(reopened, directory.resolve("restarted"));
          BlobCache cache =
              BlobCache.open(
                  new BlobCacheConfig(directory.resolve("client").toString(), 16L << 20));
          Client client =
              new Client(
                  new Registry(Collections.<Flow<?>>singletonList(new ProfileChangedFlow())),
                  cache,
                  new ClientOptions(
                      System.getenv()
                          .getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801")))) {
        provider.reply(after);
        assertEquals(2, committed(reopened, 2).getCommitCount());
        TriggerInbox inbox =
            reopened.triggerInbox(
                new TriggerInboxKey("linkedin", CONNECTION, "profileChanged", BINDING));
        long start = System.nanoTime();
        while (!inbox.pending().isEmpty()) {
          assertTrue(
              System.nanoTime() - start < TimeUnit.SECONDS.toNanos(20),
              "Waiting for durable profile delivery");
          TimeUnit.MILLISECONDS.sleep(10);
        }
        FlowResult result = client.waitForFlow(id, Duration.ofSeconds(20));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        ProfileChangedEvent change = result.getSingleOutput(ProfileChangedEvent.class);
        assertEquals(subject, change.subject);
        assertEquals("Ada", change.previous.name);
        assertEquals("Ada King", change.current.name);
        assertEquals(Collections.singletonList("name"), change.changedFields);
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
                ProfileChangedFlow.serve(project, context, cachePath);
                return null;
              });
      new Thread(task, "linkedin-example-test").start();
    }

    @Override
    public void close() throws Exception {
      context.getCancellation().cancel();
      task.get(30, TimeUnit.SECONDS);
    }
  }
}
