// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import static io.superdurable.dexconnectors.asana.AsanaEventProject.*;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.sun.net.httpserver.HttpExchange;

import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.trigger.*;

import org.junit.jupiter.api.Test;

import java.nio.file.Paths;
import java.util.*;
import java.util.concurrent.*;

class ProjectTaskChangesTest {
    @Test
    void replaysPreparedGoDeliveryBeforePollingAfterRestart() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/asana/scenarios.json");
        JsonNode expected =
                AsanaClient.JSON
                        .readTree(Paths.get(fixture).resolveSibling("task-changed.json").toFile())
                        .required("cases")
                        .get(0)
                        .required("events")
                        .get(0);
        try (AsanaEventProject provider =
                new AsanaEventProject(Collections.singletonMap(BINDING, "1234"))) {
            TriggerInboxKey key = new TriggerInboxKey("asana", CONNECTION, "taskChanged", BINDING);
            provider.open()
                    .triggerInbox(key)
                    .add(
                            new PendingTriggerEvent(
                                    expected.required("eventId").textValue(),
                                    AsanaClient.JSON.writeValueAsBytes(expected)));
            LoadedProject reopened = provider.open();
            BlockingQueue<JsonNode> deliveries = new LinkedBlockingQueue<>();
            TriggerRunner runner =
                    ProjectTaskChanges.newProjectTaskChangedTrigger(
                            reopened,
                            CONNECTION,
                            BINDING,
                            (context, event) ->
                                    deliveries.add(
                                            AsanaClient.JSON.readTree(
                                                    TriggerEventCodec.encodeTriggerEvent(
                                                            event, null))));
            TriggerContext context = new TriggerContext();
            FutureTask<Void> serving =
                    new FutureTask<>(() -> {
                        runner.run(context);
                        return null;
                    });
            new Thread(serving, "asana-inbox-replay-test").start();
            try {
                assertEquals(expected, deliveries.poll(10, TimeUnit.SECONDS));
                provider.reply(null, 412, "{\"sync\":\"fresh\"}");
                assertTrue(reopened.triggerInbox(key).pending().isEmpty());
                assertEquals(1, committed(reopened, BINDING, "fresh").getCommitCount());
                assertTrue(deliveries.isEmpty());
            } finally {
                context.getCancellation().cancel();
                ExecutionException stopped =
                        assertThrows(
                                ExecutionException.class, () -> serving.get(30, TimeUnit.SECONDS));
                assertTrue(TriggerDelivery.isTriggerDeliveryAborted(stopped.getCause()));
            }
        }
    }

    @Test
    void rateLimitPausesBothProjectsAndCancellationJoinsTheGroup() throws Exception {
        Map<String, String> projects = new LinkedHashMap<>();
        projects.put("alpha", "111");
        projects.put("beta", "222");
        try (AsanaEventProject provider = new AsanaEventProject(projects)) {
            LoadedProject project = provider.open();
            assertThrows(
                    IllegalArgumentException.class,
                    () ->
                            ProjectTaskChanges.newProjectTaskTriggerRunner(
                                    project, CONNECTION, Collections.emptyMap()));
            Map<String, TriggerTarget<TaskChangedEvent>> routes = new LinkedHashMap<>();
            for (String name : projects.keySet())
                routes.put(name, (context, event) -> fail("An empty poll delivered an event"));
            ProjectTaskChanges group =
                    ProjectTaskChanges.newProjectTaskTriggerRunner(project, CONNECTION, routes);
            TriggerContext context = new TriggerContext();
            FutureTask<Void> serving =
                    new FutureTask<>(() -> {
                        group.run(context);
                        return null;
                    });
            new Thread(serving, "asana-quota-test").start();
            try {
                HttpExchange first = provider.take();
                HttpExchange second = provider.take();
                assertNotEquals(parameter(first, "resource"), parameter(second, "resource"));
                respond(first, 412, "{\"sync\":\"base\"}");
                long limitedAt = System.nanoTime();
                second.getResponseHeaders().set("Retry-After", "8");
                respond(second, 429, "");
                HttpExchange resumed = provider.take();
                assertTrue(
                        System.nanoTime() - limitedAt >= TimeUnit.SECONDS.toNanos(8),
                        "Polled during Retry-After");
                HttpExchange other = provider.take();
                assertNotEquals(parameter(resumed, "resource"), parameter(other, "resource"));
                respond(resumed, 200, "{\"sync\":\"base\"}");
                respond(other, 200, "{\"sync\":\"base\"}");
            } finally {
                context.getCancellation().cancel();
                ExecutionException stopped =
                        assertThrows(
                                ExecutionException.class, () -> serving.get(30, TimeUnit.SECONDS));
                assertTrue(TriggerDelivery.isTriggerDeliveryAborted(stopped.getCause()));
            }
        }
    }

    @Test
    void projectPickerRejectsMissingAndUnexpectedValues() throws Exception {
        for (String invalid :
                Arrays.asList(
                        "{}",
                        "{\"projectId\":12}",
                        "{\"projectId\":\"abc\"}",
                        "{\"projectId\":\"42\",\"unexpected\":true}",
                        "{\"projectId\":\"42\",\"workspaceId\":\"abc\"}"))
            assertThrows(
                    IllegalArgumentException.class,
                    () ->
                            TaskChangedTriggerConfiguration.fromPicker(
                                    AsanaClient.JSON.readTree(invalid)));
        TaskChangedTriggerConfiguration minimal =
                TaskChangedTriggerConfiguration.fromPicker(
                        AsanaClient.JSON.readTree("{\"projectId\":\"42\"}"));
        assertEquals("", minimal.workspaceId);
        assertEquals("42", minimal.projectId);
    }
}
