// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import io.superdurable.dex.*;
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
class JiraWorkerTest {
    @TempDir Path directory;

    @Test void retriesQueriesAndRecoversEarlierWritesInDex() throws Exception {
        Map<String, JsonNode> scenarios = readScenarios();
        JsonNode search = scenarios.get("search_searched");
        JsonNode issue = scenarios.get("get_found");
        JsonNode create = scenarios.get("create_created");
        JsonNode comment = scenarios.get("comment_added");
        JsonNode transition = scenarios.get("transition_transitioned");
        JsonNode destination = scenarios.get("transition_retry_in_recorded_destination_sends_nothing");
        JsonNode movedElsewhere = scenarios.get("transition_retry_moved_elsewhere_is_unavailable");
        Queue<JsonNode> exchanges = new ConcurrentLinkedQueue<>();
        exchanges.add(siteLookup());
        enqueueWithRetry(exchanges, search);
        enqueueWithRetry(exchanges, issue);
        enqueueCreate(exchanges, create);
        enqueueComment(exchanges, comment, scenarios.get("comment_unknown_resends"));
        enqueueTransition(exchanges, transition, destination);
        enqueueTransition(exchanges, transition, movedElsewhere);
        Map<String, String> markers = new ConcurrentHashMap<>();

        AtomicReference<Throwable> failure = new AtomicReference<>();
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext("/", request -> {
            try {
                respond(request, exchanges.remove(), markers);
            } catch (Exception | AssertionError unexpected) {
                failure.compareAndSet(null, unexpected);
                reply(request, 400, "{}");
            }
        });
        server.start();
        try {
            String endpoint = "http://127.0.0.1:" + server.getAddress().getPort();
            ObjectNode credentials = JiraClient.JSON.createObjectNode()
                    .put("oauth_client_id", "fixture-application").put("oauth_client_secret", "fixture-secret")
                    .put("access_token", ConnectorConformanceTest.ACCESS).put("refresh_token", "fixture-refresh");
            JiraTestProject project = new JiraTestProject(endpoint, "", credentials,
                    Instant.now().plus(Duration.ofHours(1)));
            JiraClient connector = JiraClient.fromProject(project.open(), "jira");
            List<Flow<?>> flows = JiraWorker.registeredFlows(connector);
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
                    new Thread(serving, "jira-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(20));
                    ObjectNode searchExample = search.deepCopy();
                    ObjectNode searchInput = (ObjectNode) searchExample.required("input");
                    IssueSearchFilter filter = JiraClient.JSON.treeToValue(searchInput.remove("filter"), IssueSearchFilter.class);
                    searchInput.put("jql", filter.jql());
                    check(client, registered(flows, SearchIssuesFlow.class), SearchIssuesFlow.Search.class, SearchIssuesOutput.class, searchExample);
                    check(client, registered(flows, GetIssueFlow.class), GetIssueFlow.Lookup.class, Issue.class, issue);
                    check(client, registered(flows, CreateIssueFlow.class), CreateIssueFlow.IssueRequest.class,
                            CreateIssueOutput.class, create);
                    check(client, registered(flows, AddCommentFlow.class), AddCommentFlow.CommentRequest.class,
                            AddCommentOutput.class, comment);
                    TransitionIssueFlow transitionFlow = registered(flows, TransitionIssueFlow.class);
                    ObjectNode recovered = destination.deepCopy();
                    recovered.set("input", transition.required("input"));
                    check(client, transitionFlow, TransitionIssueFlow.TransitionRequest.class,
                            TransitionIssueOutput.class, recovered);
                    String movedFlowId = "jira-" + UUID.randomUUID();
                    client.startFlow(transitionFlow, movedFlowId, JiraClient.JSON.treeToValue(
                            transition.required("input"), TransitionIssueFlow.TransitionRequest.class));
                    FlowResult moved = client.waitForFlow(movedFlowId, Duration.ofSeconds(25));
                    assertEquals(FlowStatus.FAILED, moved.getStatus(), moved.getErrorMessage());
                    assertTrue(moved.getErrorMessage().contains("transitionUnavailable"), moved.getErrorMessage());
                }
                serving.get(20, TimeUnit.SECONDS);
            }
            assertNull(failure.get(), () -> String.valueOf(failure.get()));
            assertTrue(exchanges.isEmpty(), "unconsumed Jira exchanges");
        } finally {
            server.stop(0);
        }
    }

    private static Map<String, JsonNode> readScenarios() throws IOException {
        String fixture = System.getenv().getOrDefault("CONNECTOR_CONFORMANCE_FIXTURE", ConnectorConformanceTest.FIXTURE);
        Map<String, JsonNode> rows = new HashMap<>();
        for (JsonNode row : JiraClient.JSON.readTree(Paths.get(fixture).toFile()).required("scenarios"))
            rows.put(row.required("name").asText(), row);
        return rows;
    }

    private static JsonNode siteLookup() {
        ObjectNode reply = JiraClient.JSON.createObjectNode()
                .put("path", "/oauth/token/accessible-resources").put("method", "GET").put("status", 200);
        ObjectNode headers = reply.putObject("requestHeaders");
        headers.putArray("Accept").add("application/json");
        headers.putArray("Authorization").add("Bearer " + ConnectorConformanceTest.ACCESS);
        com.fasterxml.jackson.databind.node.ArrayNode sites = JiraClient.JSON.createArrayNode();
        sites.addObject().put("id", ConnectorConformanceTest.CLOUD).putArray("scopes").add("read:jira-work");
        sites.addObject().put("id", "11223344-a1b2-4b33-8c44-def123456780")
                .putArray("scopes").add("search:confluence");
        reply.put("body", sites.toString());
        return reply;
    }

    private static void enqueueWithRetry(Queue<JsonNode> queue, JsonNode scenario) {
        JsonNode recorded = scenario.required("exchanges").get(0);
        ObjectNode unavailability = recorded.deepCopy();
        queue.add(unavailability.put("status", 503).put("body", "{}"));
        queue.add(recorded);
    }

    private static void enqueueCreate(Queue<JsonNode> queue, JsonNode scenario) {
        ObjectNode accepted = scenario.required("exchanges").get(0).deepCopy();
        JsonNode result = scenario.required("expected").required("output");
        String issueId = result.required("issueId").asText();
        String path = "/issue/" + issueId;
        accepted.put("captureMarker", "issue").put("body",
                JiraClient.JSON.createObjectNode().put("id", issueId).putNull("key").toString());
        queue.add(accepted);

        ObjectNode found = JiraClient.JSON.createObjectNode().put("method", "GET").put("path", path).put("status", 200);
        ObjectNode headers = found.putObject("requestHeaders");
        headers.putArray("Accept").add("application/json");
        headers.putArray("Authorization").add("Bearer " + ConnectorConformanceTest.ACCESS);
        ObjectNode query = found.putObject("query");
        query.putArray("fields").add("summary");
        query.putArray("properties").add(JiraFencedMutation.CALL_PROPERTY);
        ObjectNode resource = JiraClient.JSON.createObjectNode().put("id", issueId).put("key", result.required("issueKey").asText());
        resource.putObject("fields").put("summary", result.required("summary").asText());
        found.put("body", resource.toString());
        ObjectNode unavailable = found.deepCopy();
        queue.add(unavailable.put("status", 503).put("body", "{}"));
        queue.add(found);

        ObjectNode property = JiraClient.JSON.createObjectNode().put("method", "GET").put("status", 200)
                .put("path", path + "/properties/" + JiraFencedMutation.CALL_PROPERTY).put("restoreMarker", "issue");
        property.set("requestHeaders", headers);
        property.put("body", JiraClient.JSON.createObjectNode()
                .put("key", JiraFencedMutation.CALL_PROPERTY).put("value", "<call-marker>").toString());
        queue.add(property);
    }

    private static void enqueueComment(Queue<JsonNode> queue, JsonNode success, JsonNode unknown) throws IOException {
        ObjectNode failure = unknown.required("exchanges").get(0).deepCopy();
        queue.add(failure.put("captureMarker", "comment"));
        ObjectNode missing = unknown.required("exchanges").get(1).deepCopy();
        queue.add(missing);
        ObjectNode stored = (ObjectNode) JiraClient.JSON.readTree(success.required("exchanges").get(0).required("body").asText());
        stored.putArray("properties").addObject().put("key", JiraFencedMutation.CALL_PROPERTY).put("value", "<call-marker>");
        ObjectNode response = JiraClient.JSON.createObjectNode();
        response.putArray("comments").add(stored);
        ObjectNode recovered = missing.deepCopy();
        queue.add(recovered.put("body", response.toString()).put("restoreMarker", "comment"));
    }

    private static void enqueueTransition(Queue<JsonNode> queue, JsonNode start, JsonNode readBack) {
        JsonNode steps = start.required("exchanges");
        queue.add(steps.get(0));
        ObjectNode unknown = steps.get(1).deepCopy();
        queue.add(unknown.put("status", 500).put("body", "{}"));
        queue.add(readBack.required("exchanges").get(0));
    }

    private static void respond(HttpExchange request, JsonNode exchange, Map<String, String> markers) throws IOException {
        assertEquals(exchange.required("method").asText(), request.getRequestMethod());
        String path = exchange.required("path").asText();
        String expectedPath = path.startsWith("/oauth/") ? path
                : "/ex/jira/" + ConnectorConformanceTest.CLOUD + "/rest/api/3" + path;
        assertEquals(expectedPath, request.getRequestURI().getPath());
        assertNull(request.getRequestHeaders().getFirst("Idempotency-Key"));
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
            JsonNode actual = JiraClient.JSON.readTree(request.getRequestBody());
            ObjectNode expectedBody = exchange.required("requestBody").deepCopy();
            if (exchange.has("captureMarker")) {
                String slot = exchange.required("captureMarker").asText();
                String marker = actual.required("properties").get(0).required("value").asText();
                assertTrue(marker.matches("[0-9a-f]{64}"));
                assertNull(markers.putIfAbsent(slot, marker), "Jira received a second write");
                ((ObjectNode) expectedBody.required("properties").get(0)).put("value", marker);
            }
            assertEquals(expectedBody, actual);
        } else {
            assertEquals(-1, request.getRequestBody().read());
        }
        String body = exchange.required("body").asText();
        if (exchange.has("restoreMarker")) {
            String marker = markers.get(exchange.required("restoreMarker").asText());
            assertNotNull(marker);
            body = body.replace("<call-marker>", marker);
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
        String id = "jira-" + UUID.randomUUID();
        client.startFlow(flow, id, JiraClient.JSON.treeToValue(row.required("input"), inputType));
        FlowResult result = client.waitForFlow(id, Duration.ofSeconds(25));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        JsonNode output = JiraClient.JSON.valueToTree(result.getSingleOutput(outputType));
        assertTrue(row.required("expected").required("output").equals((expected, actual) ->
                expected.isNumber() && actual.isNumber() ? expected.decimalValue().compareTo(actual.decimalValue())
                        : expected.equals(actual) ? 0 : 1, output), output::toString);
    }
}
