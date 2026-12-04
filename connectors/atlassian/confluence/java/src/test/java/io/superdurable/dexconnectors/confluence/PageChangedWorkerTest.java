// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import io.superdurable.dex.BlobCache;
import io.superdurable.dex.BlobCacheConfig;
import io.superdurable.dex.Client;
import io.superdurable.dex.ClientOptions;
import io.superdurable.dex.Flow;
import io.superdurable.dex.FlowResult;
import io.superdurable.dex.FlowStatus;
import io.superdurable.dex.Registry;
import io.superdurable.dex.exceptions.FlowNotFoundException;
import io.superdurable.dexconnectors.sdk.ConnectorUIUnit;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.trigger.TriggerContext;
import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

@Tag("dex-dev")
class PageChangedWorkerTest {
    private static final String CLOUD = ConnectorConformanceTest.CLOUD;
    private static final String BINDING = "watched-page-changes";
    private static final PollCursorKey CURSOR_KEY = new PollCursorKey("confluence", "confluence", "pageChanged", BINDING);
    @TempDir Path directory;

    @Test void resumesTheSavedSearchAcrossAWorkerRestart() throws Exception {
        auditPicker();
        Instant observedAt = Instant.now();
        long now = observedAt.getEpochSecond() * 1_000_000_000L + observedAt.getNano();
        SiteSearch provider = new SiteSearch(Long.toString(now), Long.toString(now + 1));
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext("/", provider::handle);
        server.start();
        try {
            String endpoint = "http://127.0.0.1:" + server.getAddress().getPort();
            ConfluenceTestProject project = project(endpoint);
            String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
            Registry registry = new Registry(Collections.<Flow<?>>singletonList(new PageChangedFlow()));
            try (BlobCache cache = BlobCache.open(new BlobCacheConfig(directory.resolve("observer").toString(), 16L << 20));
                    Client observer = new Client(registry, cache, new ClientOptions(address))) {
                LoadedProject initial = project.open();
                withWorker(initial, directory.resolve("seed"), () -> {
                    awaitCommit(initial.pollCursorStore(CURSOR_KEY), 1);
                    assertAbsent(observer, provider.firstPage, 1);
                });
                LoadedProject restored = project.open();
                withWorker(restored, directory.resolve("resumed"), () -> {
                    awaitCommit(restored.pollCursorStore(CURSOR_KEY), 5);
                    PageChangedFlow.PageChangeInput edited = awaitFlow(observer, provider.firstPage, 3);
                    assertEquals("updated", edited.changeKind);
                    PageChangedFlow.PageChangeInput created = awaitFlow(observer, provider.secondPage, 1);
                    assertEquals("created", created.changeKind);
                    assertAbsent(observer, provider.firstPage, 1);
                    assertAbsent(observer, provider.firstPage, 2);
                });
                verifyState(restored, provider);
            }
            provider.verify();
        } finally {
            server.stop(0);
        }
    }

    private static void verifyState(LoadedProject project, SiteSearch provider) throws Exception {
        PollCursorState state = project.pollCursorStore(CURSOR_KEY).readPollCursor().getState();
        JsonNode cursor = ConfluenceClient.JSON.readTree(state.getToken());
        assertEquals(5, state.getCommitCount());
        assertEquals(0, state.getResetCount());
        assertEquals(CLOUD, cursor.required("cloudId").asText());
        assertEquals("OPS", cursor.required("spaceKey").asText());
        assertFalse(cursor.has("scan"));
        List<KeyedSnapshotEntry> tracked = state.getSnapshot().getEntries();
        assertEquals(2, tracked.size());
        assertEquals(provider.firstPage, tracked.get(0).getKey());
        assertEquals(3, ConfluenceClient.JSON.readTree(tracked.get(0).getValue()).required("versionNumber").asLong());
        assertEquals(2, tracked.get(0).getSeen());
        assertEquals(5, tracked.get(1).getSeen());
        assertTrue(project.triggerInbox(new TriggerInboxKey("confluence", "confluence", "pageChanged", BINDING))
                .pending().isEmpty());
    }

    private static void auditPicker() {
        ConnectorUIUnit field = PageChangedFlow.pageChangedBinding().getConfigurationUI().getUnits().get(0);
        assertEquals("spacePicker", field.getUnitId());
        assertFalse(field.isRequired());
        List<String> outputs = Arrays.asList("spaceId", "spaceKey", "spaceName");
        assertEquals(outputs.size(), field.getBindings().size());
        for (int index = 0; index < outputs.size(); index++) {
            assertEquals(outputs.get(index), field.getBindings().get(index).getPort());
            assertEquals("/" + outputs.get(index), field.getBindings().get(index).getJsonPointer());
        }
        assertTrue(field.getDescription().contains("https://<your-site>.atlassian.net/wiki/spaces"));
        assertTrue(field.getDescription().contains("non-secret"));
        assertTrue(field.getDescription().contains("blank to watch every visible space"));
    }

    private static ConfluenceTestProject project(String endpoint) throws IOException {
        ObjectNode settings = ConfluenceClient.JSON.createObjectNode()
                .put("connectorId", "confluence").put("connectionName", "confluence")
                .put("triggerName", "pageChanged").put("bindingName", BINDING);
        settings.putObject("configuration").put("spaceKey", "OPS").put("spaceId", "98306").put("spaceName", "Operations");
        ObjectNode keys = ConfluenceClient.JSON.createObjectNode().put("oauth_client_id", "fixture-client")
                .put("oauth_client_secret", "fixture-secret").put("access_token", ConnectorConformanceTest.ACCESS)
                .put("refresh_token", "fixture-refresh");
        return new ConfluenceTestProject(endpoint, CLOUD, keys, Instant.now().plus(Duration.ofHours(1)),
                Duration.ofSeconds(10).toNanos(), settings);
    }

    private static void withWorker(LoadedProject project, Path cache, Verification verify) throws Exception {
        TriggerContext context = new TriggerContext();
        FutureTask<Void> running = new FutureTask<>(() -> {
            PageChangedFlow.serve(project, context, cache);
            return null;
        });
        new Thread(running, "confluence-page-change-test").start();
        try {
            verify.run();
        } finally {
            context.getCancellation().cancel();
            running.get(20, TimeUnit.SECONDS);
        }
    }

    private static void awaitCommit(PollCursorStore cursor, long target) throws Exception {
        long end = System.nanoTime() + Duration.ofSeconds(30).toNanos();
        while (System.nanoTime() < end) {
            PollCursorState state = cursor.readPollCursor().getState();
            if (state != null && state.getCommitCount() >= target) return;
            TimeUnit.MILLISECONDS.sleep(50);
        }
        fail("Confluence cursor did not reach commit " + target);
    }

    private static PageChangedFlow.PageChangeInput awaitFlow(Client observer, String pageId, long version)
            throws InterruptedException {
        String flowId = flowId(pageId, version);
        long end = System.nanoTime() + Duration.ofSeconds(12).toNanos();
        while (true) {
            try {
                FlowResult result = observer.waitForFlow(flowId, Duration.ofSeconds(2));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                PageChangedFlow.PageChangeInput event = result.getSingleOutput(PageChangedFlow.PageChangeInput.class);
                assertEquals(pageId, event.pageId);
                assertEquals(version, event.version);
                assertEquals(CLOUD, event.cloudId);
                assertEquals("OPS", event.spaceKey);
                return event;
            } catch (FlowNotFoundException waiting) {
                if (System.nanoTime() >= end) throw waiting;
                TimeUnit.MILLISECONDS.sleep(50);
            }
        }
    }

    private static void assertAbsent(Client observer, String pageId, long version) {
        assertThrows(FlowNotFoundException.class, () -> observer.waitForFlow(flowId(pageId, version), Duration.ofSeconds(1)));
    }

    private static String flowId(String pageId, long version) {
        PageSummary page = new PageSummary(pageId, "Title", "current", "98306", "OPS",
                version, Rfc3339NanoTimestamp.now(), "");
        return "java-" + PageChangeFetcher.event(CLOUD, page).getId();
    }

    @FunctionalInterface
    private interface Verification {
        void run() throws Exception;
    }

    private static final class SiteSearch {
        final String firstPage;
        final String secondPage;
        final List<SearchCall> requests = new ArrayList<>();
        final AtomicReference<Throwable> failure = new AtomicReference<>();

        SiteSearch(String firstPage, String secondPage) {
            this.firstPage = firstPage;
            this.secondPage = secondPage;
        }

        synchronized void handle(HttpExchange request) throws IOException {
            try {
                dispatch(request);
            } catch (IOException | RuntimeException | AssertionError invalid) {
                failure.compareAndSet(null, invalid);
                respond(request, 400, "{}");
            } finally {
                request.close();
            }
        }

        private void dispatch(HttpExchange request) throws IOException {
            assertEquals("GET", request.getRequestMethod());
            assertEquals("/ex/confluence/" + CLOUD + "/wiki/rest/api/content/search", request.getRequestURI().getPath());
            assertEquals("Bearer " + ConnectorConformanceTest.ACCESS, request.getRequestHeaders().getFirst("Authorization"));
            Map<String, String> query = new HashMap<>();
            for (String form : request.getRequestURI().getRawQuery().split("&")) {
                String[] pair = form.split("=", 2);
                query.put(URLDecoder.decode(pair[0], "UTF-8"), URLDecoder.decode(pair[1], "UTF-8"));
            }
            assertEquals("100", query.get("limit"));
            assertEquals("space,version", query.get("expand"));
            String cql = query.remove("cql");
            assertTrue(cql.startsWith("type = page AND space = \"OPS\" AND lastmodified >= \""));
            assertTrue(cql.endsWith("\" ORDER BY lastmodified DESC"));
            String cursor = query.getOrDefault("cursor", "");
            requests.add(new SearchCall(cql, cursor));
            switch (requests.size()) {
                case 1:
                    assertEquals("", cursor);
                    respond(request, 200, results("", page(firstPage, 1)));
                    return;
                case 2:
                    assertEquals("", cursor);
                    request.getResponseHeaders().set("Retry-After", "1");
                    respond(request, 429, "{}");
                    return;
                case 3:
                    assertEquals("", cursor);
                    respond(request, 200, results("expired", page(firstPage, 3)));
                    return;
                case 4:
                    assertEquals("expired", cursor);
                    respond(request, 400, "{}");
                    return;
                case 5:
                    assertEquals("", cursor);
                    respond(request, 200, results("second", page(firstPage, 3)));
                    return;
                case 6:
                    assertEquals("second", cursor);
                    respond(request, 200, results("", page(firstPage, 2), page(secondPage, 1)));
                    return;
                default:
                    fail("unexpected pageChanged provider request");
            }
        }

        synchronized void verify() {
            assertNull(failure.get(), () -> String.valueOf(failure.get()));
            assertEquals(6, requests.size());
            assertTrue(requests.get(2).receivedAt - requests.get(1).receivedAt >= Duration.ofSeconds(10).toNanos());
            for (int index = 3; index < requests.size(); index++) assertEquals(requests.get(2).cql, requests.get(index).cql);
            assertEquals(Arrays.asList("", "", "", "expired", "", "second"),
                    Arrays.asList(requests.get(0).cursor, requests.get(1).cursor, requests.get(2).cursor,
                            requests.get(3).cursor, requests.get(4).cursor, requests.get(5).cursor));
        }

        private static ObjectNode page(String id, int version) {
            ObjectNode item = ConfluenceClient.JSON.createObjectNode()
                    .put("id", id).put("type", "page").put("title", "Remote work policy").put("status", "current");
            item.putObject("space").put("id", 98306).put("key", "OPS");
            item.putObject("version").put("number", version).put("when", Rfc3339NanoTimestamp.now().toString());
            return item;
        }

        private static String results(String next, ObjectNode... pages) {
            ObjectNode response = ConfluenceClient.JSON.createObjectNode();
            ArrayNode results = response.putArray("results");
            for (ObjectNode page : pages) results.add(page);
            response.putObject("_links").put("base", "https://ops.atlassian.net/wiki")
                    .put("next", next.isEmpty() ? "" : "/wiki/rest/api/content/search?cursor=" + next);
            return response.toString();
        }

        private static void respond(HttpExchange request, int status, String json) throws IOException {
            byte[] body = json.getBytes(StandardCharsets.UTF_8);
            request.getResponseHeaders().set("Content-Type", "application/json");
            request.sendResponseHeaders(status, body.length);
            try (OutputStream stream = request.getResponseBody()) {
                stream.write(body);
            }
        }
    }

    private static final class SearchCall {
        final String cql;
        final String cursor;
        final long receivedAt = System.nanoTime();

        SearchCall(String cql, String cursor) {
            this.cql = cql;
            this.cursor = cursor;
        }
    }
}
