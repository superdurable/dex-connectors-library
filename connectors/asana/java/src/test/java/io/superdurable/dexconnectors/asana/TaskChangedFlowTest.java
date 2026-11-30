// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import static io.superdurable.dexconnectors.asana.AsanaEventProject.*;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.trigger.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.*;

@Tag("dex-dev")
class TaskChangedFlowTest {
    @TempDir Path directory;

    @Test
    void restartsFromProjectStorageReseedsAndCompletesAFlow() throws Exception {
        try (AsanaEventProject provider =
                new AsanaEventProject(Collections.singletonMap(BINDING, "1234"))) {
            LoadedProject first = provider.open();
            try (RunningWorker initial = new RunningWorker(first, directory.resolve("initial"))) {
                provider.reply(null, 412, "{\"sync\":\"expired\"}");
                assertEquals(1, committed(first, BINDING, "expired").getCommitCount());
            }
            LoadedProject reopened = provider.open();
            String seed = UUID.randomUUID().toString();
            String identity =
                    String.join("\0", seed, "1234", "42", "added", "2026-01-01T00:00:00Z", "", "");
            String id =
                    "asana-task-change-asana-"
                            + GoCompatibleJson.sha256Hex(identity.getBytes(StandardCharsets.UTF_8))
                                    .substring(0, 32);
            try (RunningWorker running =
                            new RunningWorker(reopened, directory.resolve("restarted"));
                    BlobCache cache =
                            BlobCache.open(
                                    new BlobCacheConfig(
                                            directory.resolve("client").toString(), 16L << 20));
                    Client client =
                            new Client(
                                    new Registry(
                                            Collections.<Flow<?>>singletonList(
                                                    new TaskChangedFlow())),
                                    cache,
                                    new ClientOptions(
                                            System.getenv()
                                                    .getOrDefault(
                                                            "DEX_FLOW_SERVICE_ADDRESS",
                                                            "127.0.0.1:8801")))) {
                provider.reply("expired", 412, "{\"sync\":\"invalid\"}");
                provider.reply(null, 200, "{\"sync\":\"" + seed + "\",\"data\":[]}");
                provider.reply(
                        seed,
                        200,
                        "{\"sync\":\"next\",\"has_more\":true,\"data\":[{\"resource\":{\"gid\":\"42\","
                            + "\"resource_type\":\"task\",\"name\":\"Review\"},\"action\":\"added\",\"created_at\":\"2026-01-01T00:00:00Z\"}]}");
                provider.reply("next", 200, "{\"sync\":\"next\",\"data\":[]}");
                PollCursorState cursor = committed(reopened, BINDING, "next");
                assertEquals(3, cursor.getCommitCount());
                assertEquals(1, cursor.getResetCount());
                assertNotNull(cursor.getLastResetAtUnixMs());
                FlowResult result = client.waitForFlow(id, Duration.ofSeconds(20));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                TaskChangedEvent output = result.getSingleOutput(TaskChangedEvent.class);
                assertEquals(TaskChangeAction.ADDED, output.action);
                assertEquals("42", output.task.id);
                assertEquals("Review", output.task.name);
                assertTrue(
                        reopened.triggerInbox(
                                        new TriggerInboxKey(
                                                "asana", CONNECTION, "taskChanged", BINDING))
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
                    new FutureTask<>(() -> {
                        TaskChangedFlow.serve(project, context, cachePath);
                        return null;
                    });
            new Thread(task, "asana-example-test").start();
        }

        @Override
        public void close() throws Exception {
            context.getCancellation().cancel();
            task.get(30, TimeUnit.SECONDS);
        }
    }
}
