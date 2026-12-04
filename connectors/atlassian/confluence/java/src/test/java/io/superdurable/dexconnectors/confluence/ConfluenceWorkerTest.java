// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.Duration;
import java.time.Instant;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicReference;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

@Tag("dex-dev")
class ConfluenceWorkerTest {
    @TempDir Path directory;

    @Test void retriesQueriesAndReconcilesPageWritesInDex() throws Exception {
        Map<String, JsonNode> scenarios = readScenarios();
        JsonNode search = scenarios.get("searchPages-success");
        JsonNode storage = scenarios.get("getPage-success");
        JsonNode adf = scenarios.get("getPage-adf");
        Queue<JsonNode> exchanges = new ConcurrentLinkedQueue<>();
        exchanges.add(siteLookup());
        enqueueWithRetry(exchanges, search);
        enqueueWithRetry(exchanges, storage);
        enqueueWithRetry(exchanges, adf);

        JsonNode create = scenarios.get("createPage-confirmed-prior-send");
        scenarios.get("createPage-server-error").required("exchanges").forEach(exchanges::add);
        ObjectNode titleLookup = create.required("exchanges").get(0).deepCopy();
        ObjectNode currentPage = (ObjectNode) ConfluenceClient.JSON.readTree(titleLookup.required("body").asText());
        ((ObjectNode) currentPage.required("results").get(0)).put("createdAt", Rfc3339NanoTimestamp.now().toString());
        exchanges.add(titleLookup.put("body", currentPage.toString()));

        ObjectNode update = scenarios.get("updatePage-success").deepCopy();
        ((ObjectNode) update.required("expected").required("output")).put("isConfirmedByReadBack", true);
        enqueueUpdate(exchanges, scenarios.get("updatePage-server-error"), false);
        enqueueUpdate(exchanges, scenarios.get("updatePage-version-conflict"), true);
        ObjectNode comment = scenarios.get("addComment-confirmed-prior-send").deepCopy();
        ObjectNode write = scenarios.get("addComment-success").required("exchanges").get(0).deepCopy();
        exchanges.add(write.put("status", 500).put("body", "{}"));
        ObjectNode commentsRead = comment.required("exchanges").get(0).deepCopy();
        JsonNode comments = ConfluenceClient.JSON.readTree(commentsRead.required("body").asText()).required("results");
        String createdAt = Rfc3339NanoTimestamp.now().toString();
        ObjectNode matching = comments.get(0).deepCopy();
        ((ObjectNode) matching.required("version")).put("createdAt", createdAt);
        ((ObjectNode) matching.required("body").required("storage")).put("value", "<p><strong>App</strong> roved</p>");
        ((ObjectNode) comments.get(0)).put("id", "700000");
        ((com.fasterxml.jackson.databind.node.ArrayNode) comments).add(matching);
        ObjectNode commentsResponse = ConfluenceClient.JSON.createObjectNode().set("results", comments);
        exchanges.add(commentsRead.put("body", commentsResponse.toString()));
        ((ObjectNode) comment.required("expected").required("output")).put("createdAt", createdAt);

        AtomicReference<String> recordedVersionMessage = new AtomicReference<>();

        AtomicReference<Throwable> failure = new AtomicReference<>();
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext("/", request -> {
            try {
                respond(request, exchanges.remove(), recordedVersionMessage);
            } catch (Exception | AssertionError unexpected) {
                failure.compareAndSet(null, unexpected);
                reply(request, 400, "{}");
            }
        });
        server.start();
        try {
            String endpoint = "http://127.0.0.1:" + server.getAddress().getPort();
            ObjectNode credentials = ConfluenceClient.JSON.createObjectNode()
                    .put("oauth_client_id", "fixture-application").put("oauth_client_secret", "fixture-secret")
                    .put("access_token", ConnectorConformanceTest.ACCESS).put("refresh_token", "fixture-refresh");
            ConfluenceTestProject project = new ConfluenceTestProject(endpoint, "", credentials,
                    Instant.now().plus(Duration.ofHours(1)));
            ConfluenceClient connector = ConfluenceClient.fromProject(project.open(), "confluence");
            List<Flow<?>> flows = ConfluenceWorker.registeredFlows(connector);
            Registry registry = new Registry(flows);
            String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
            FutureTask<Void> serving;
            try (BlobCache cache = BlobCache.open(new BlobCacheConfig(directory.resolve("blobs").toString(), 16L << 20));
                    Client client = new Client(registry, cache, new ClientOptions(address))) {
                try (Worker worker = new Worker(registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
                    serving = new FutureTask<>(() -> {
                        worker.start();
                        return null;
                    });
                    new Thread(serving, "confluence-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(20));
                    check(client, registered(flows, SearchPagesFlow.class), SearchPagesInput.class, SearchPagesOutput.class, search);
                    check(client, registered(flows, GetPageFlow.class), GetPageInput.class, Page.class, storage);
                    check(client, registered(flows, GetPageFlow.class), GetPageInput.class, Page.class, adf);
                    check(client, registered(flows, CreatePageFlow.class), CreatePageInput.class, CreatePageOutput.class, create);
                    check(client, registered(flows, UpdatePageFlow.class), UpdatePageInput.class, UpdatePageOutput.class, update);
                    check(client, registered(flows, AddCommentFlow.class), AddCommentInput.class, AddCommentOutput.class, comment);
                }
                serving.get(20, TimeUnit.SECONDS);
            }
            assertNull(failure.get(), () -> String.valueOf(failure.get()));
            assertTrue(exchanges.isEmpty(), "unconsumed Confluence exchanges");
        } finally {
            server.stop(0);
        }
    }

    private static Map<String, JsonNode> readScenarios() throws IOException {
        String fixture = System.getenv().getOrDefault("CONNECTOR_CONFORMANCE_FIXTURE", ConnectorConformanceTest.FIXTURE);
        Map<String, JsonNode> rows = new HashMap<>();
        for (JsonNode row : ConfluenceClient.JSON.readTree(Paths.get(fixture).toFile()).required("scenarios"))
            rows.put(row.required("name").asText(), row);
        return rows;
    }

    private static JsonNode siteLookup() {
        ObjectNode reply = ConfluenceClient.JSON.createObjectNode()
                .put("path", "/oauth/token/accessible-resources").put("method", "GET").put("status", 200);
        ObjectNode headers = reply.putObject("requestHeaders");
        headers.putArray("Accept").add("application/json");
        headers.putArray("Authorization").add("Bearer " + ConnectorConformanceTest.ACCESS);
        com.fasterxml.jackson.databind.node.ArrayNode sites = ConfluenceClient.JSON.createArrayNode();
        sites.addObject().put("id", ConnectorConformanceTest.CLOUD).putArray("scopes").add("search:confluence");
        sites.addObject().put("id", "11223344-a1b2-4b33-8c44-def123456780")
                .putArray("scopes").add("read:jira-work");
        reply.put("body", sites.toString());
        return reply;
    }

    private static void enqueueWithRetry(Queue<JsonNode> queue, JsonNode scenario) {
        JsonNode recorded = scenario.required("exchanges").get(0);
        ObjectNode unavailability = recorded.deepCopy();
        queue.add(unavailability.put("status", 503).put("body", "{}"));
        queue.add(recorded);
    }

    private static void enqueueUpdate(Queue<JsonNode> queue, JsonNode scenario, boolean historical) {
        JsonNode exchanges = scenario.required("exchanges");
        queue.add(((ObjectNode) exchanges.get(0).deepCopy()).put("captureVersionMessage", true));
        queue.add(exchanges.get(1));
        if (historical) queue.add(((ObjectNode) exchanges.get(2).deepCopy()).put("returnVersionMessage", true));
    }

    private static void respond(HttpExchange request, JsonNode exchange, AtomicReference<String> versionMessage)
            throws IOException {
        assertEquals(exchange.required("method").asText(), request.getRequestMethod());
        assertEquals(exchange.required("path").asText(), request.getRequestURI().getPath());
        Map<String, String> query = new HashMap<>();
        String raw = request.getRequestURI().getRawQuery();
        if (raw != null) {
            for (String pair : raw.split("&")) {
                String[] entry = pair.split("=", 2);
                query.put(URLDecoder.decode(entry[0], "UTF-8"), URLDecoder.decode(entry[1], "UTF-8"));
            }
        }
        Map<String, String> expected = new HashMap<>();
        exchange.path("query").fields().forEachRemaining(entry ->
                expected.put(entry.getKey(), entry.getValue().get(0).asText()));
        assertEquals(expected, query);
        exchange.required("requestHeaders").fields().forEachRemaining(entry -> assertEquals(
                entry.getValue().get(0).asText(), request.getRequestHeaders().getFirst(entry.getKey())));
        if (exchange.has("requestBody")) {
            JsonNode actual = ConfluenceClient.JSON.readTree(request.getRequestBody());
            ObjectNode expectedBody = exchange.required("requestBody").deepCopy();
            if (exchange.path("captureVersionMessage").asBoolean(false)) {
                String message = actual.required("version").required("message").asText();
                assertTrue(message.matches("Updated policy \\[dex:[0-9a-f]{16}\\]"));
                if (!versionMessage.compareAndSet(null, message)) assertEquals(versionMessage.get(), message);
                ((ObjectNode) expectedBody.required("version")).put("message", message);
            }
            assertEquals(expectedBody, actual);
        }
        String body = exchange.required("body").asText();
        if (exchange.path("returnVersionMessage").asBoolean(false)) {
            ObjectNode history = (ObjectNode) ConfluenceClient.JSON.readTree(body);
            body = history.put("message", versionMessage.get()).toString();
        }
        reply(request, exchange.required("status").asInt(), body);
    }

    private static void reply(HttpExchange exchange, int status, String body) throws IOException {
        byte[] bytes = body.getBytes(StandardCharsets.UTF_8);
        exchange.getResponseHeaders().set("Content-Type", "application/json");
        exchange.sendResponseHeaders(status, bytes.length);
        try (OutputStream output = exchange.getResponseBody()) {
            output.write(bytes);
        } finally {
            exchange.close();
        }
    }

    private static <F extends Flow<?>> F registered(List<Flow<?>> flows, Class<F> type) {
        return flows.stream().filter(type::isInstance).map(type::cast).findFirst().orElseThrow(AssertionError::new);
    }

    private static <Input, Output> void check(Client client, Flow<Input> flow, Class<Input> inputType,
            Class<Output> outputType, JsonNode row) throws Exception {
        String id = "confluence-" + UUID.randomUUID();
        client.startFlow(flow, id, ConfluenceClient.JSON.treeToValue(row.required("input"), inputType));
        FlowResult result = client.waitForFlow(id, Duration.ofSeconds(25));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        JsonNode output = ConfluenceClient.JSON.valueToTree(result.getSingleOutput(outputType));
        assertTrue(row.required("expected").required("output").equals((expected, actual) ->
                expected.isNumber() && actual.isNumber() ? expected.decimalValue().compareTo(actual.decimalValue())
                        : expected.equals(actual) ? 0 : 1, output), output::toString);
    }
}
