// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.TriggerEventCodec;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.trigger.TriggerEvent;

import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.atomic.AtomicInteger;

class TaskEventFetcherTest {
    private static final String TOKEN = "test-only-secret";
    private static final String POSITION = "{\"projectId\":\"1234\",\"sync\":\"previous\"}";

    @Test
    void replaysGoTaskChanges() throws Exception {
        String path =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/asana/scenarios.json");
        JsonNode recording =
                AsanaClient.JSON.readTree(
                        Paths.get(path).resolveSibling("task-changed.json").toFile());
        for (JsonNode scenario : recording.required("cases")) {
            String sync = scenario.required("requestedSync").textValue();
            String raw = scenario.required("providerPage").textValue();
            TaskEventFetcher fetcher =
                    new TaskEventFetcher(
                            new AsanaClient(
                                    call -> new SecretString(TOKEN),
                                    "https://app.asana.com/api/1.0",
                                    request -> {
                                        assertEquals("GET", request.getMethod());
                                        URI uri = URI.create(request.getUrl());
                                        assertEquals("/api/1.0/events", uri.getPath());
                                        assertEquals(
                                                "opt_fields=action,created_at,user.name,resource.name,resource.resource_type,"
                                                    + "resource.resource_subtype,parent.name,parent.resource_type,change.field,change.action,"
                                                    + "change.new_value,change.added_value,change.removed_value&resource=1234&sync="
                                                        + sync,
                                                uri.getQuery());
                                        assertEquals(
                                                "Bearer " + TOKEN,
                                                request.getHeaders().get("Authorization"));
                                        return response(200, raw);
                                    },
                                    100000),
                            new ConnectionRef("asana", "watcher"),
                            "1234");
            TaskEventFetcher.Page page =
                    fetcher.fetch(
                            AsanaClient.JSON.writeValueAsString(
                                    AsanaClient.JSON
                                            .createObjectNode()
                                            .put("projectId", "1234")
                                            .put("sync", sync)));
            ArrayNode events = AsanaClient.JSON.createArrayNode();
            for (TriggerEvent<TaskChangedEvent> event : page.events) {
                events.add(
                        AsanaClient.JSON.readTree(
                                TriggerEventCodec.encodeTriggerEvent(event, null)));
            }
            assertEquals(scenario.required("events"), events, scenario.required("name").asText());
            assertEquals(AsanaClient.JSON.readTree(raw).path("has_more").asBoolean(), page.hasMore);
            assertEquals(
                    "{\"projectId\":\"1234\",\"sync\":\"next\\u003c\\u0026\\u003e\"}", page.token);
        }
    }

    @Test
    void seedsAndClassifiesCursorExpiryAndRateLimits() throws Exception {
        TaskEventFetcher seed = fetcher(412, "{\"sync\":\"seed\"}", 50);
        assertEquals("{\"projectId\":\"1234\",\"sync\":\"seed\"}", seed.fetch(null).token);
        assertTrue(seed.fetch(null).events.isEmpty());
        assertThrows(TaskEventFetcher.InvalidCursor.class, () -> seed.fetch(POSITION));
        assertThrows(IOException.class, () -> fetcher(412, "{}", 50).fetch(null));
        assertEquals(
                Duration.ofSeconds(7),
                assertThrows(
                                TaskEventFetcher.RateLimited.class,
                                () -> fetcher(429, "", 50).fetch(POSITION))
                        .retryAfter);
        AtomicInteger requests = new AtomicInteger();
        TaskEventFetcher uncalled =
                new TaskEventFetcher(
                        new AsanaClient(call -> {
                            requests.incrementAndGet();
                            return new SecretString(TOKEN);
                        }),
                        new ConnectionRef("asana", "watcher"),
                        "1234");
        for (String cursor : Arrays.asList("{}", "broken", "{\"projectId\":\"88\",\"sync\":\"a\"}"))
            assertThrows(TaskEventFetcher.InvalidCursor.class, () -> uncalled.fetch(cursor));
        assertEquals(0, requests.get());
    }

    @Test
    void rejectsMalformedOversizedAndCredentialBearingPages() {
        String task =
                "{\"action\":\"added\",\"resource\":{\"resource_type\":\"task\",\"gid\":\"12\"}}";
        for (String data :
                Arrays.asList(
                        "[3]",
                        "[{\"action\":true}]",
                        "[{\"change\":{\"action\":[]}}]",
                        "[" + task.replace("added", "other") + "]",
                        "[" + task.replace("\"12\"", "false") + "]",
                        "[" + String.join(",", Collections.nCopies(101, task)) + "]",
                        "["
                                + task.replace(
                                        "\"12\"", "\"12\",\"name\":\"test-only-\\u0073ecret\"")
                                + "]")) {
            assertThrows(
                    IOException.class,
                    () ->
                            fetcher(200, "{\"sync\":\"n\",\"data\":" + data + "}", 50000)
                                    .fetch(POSITION));
        }
        for (String body :
                Arrays.asList(
                        "{\"sync\":\"test-only-\\u0073ecret\"}",
                        "{\"sync\":\"" + TOKEN + "\"}",
                        "{\"sync\":\"n\"} trailing",
                        "{\"sync\":\"n\",\"has_more\":\"false\"}"))
            assertThrows(IOException.class, () -> fetcher(200, body, 500).fetch(POSITION));
        assertThrows(IOException.class, () -> fetcher(200, "{\"sync\":\"n\"}", 2).fetch(POSITION));
    }

    private static TaskEventFetcher fetcher(int status, String raw, long limit) {
        return new TaskEventFetcher(
                new AsanaClient(
                        call -> new SecretString(TOKEN),
                        "https://app.asana.com",
                        request -> response(status, raw),
                        limit),
                new ConnectionRef("asana", "watcher"),
                "1234");
    }

    private static ProviderHttpResponse response(int status, String raw) {
        return ProviderHttpResponse.buffered(
                status,
                new ProviderHttpHeaders(
                        Collections.singletonMap("Retry-After", Collections.singletonList("7"))),
                raw.getBytes(StandardCharsets.UTF_8));
    }
}
