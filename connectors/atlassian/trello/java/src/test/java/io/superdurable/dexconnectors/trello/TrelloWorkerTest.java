// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicReference;

@Tag("dex-dev")
class TrelloWorkerTest {
    @TempDir Path directory;

    @Test
    void operationsRecoverAfterProviderRetry() throws Exception {
        Map<String, JsonNode> rows = readScenarios();
        JsonNode get = rows.get("getCard-success");
        JsonNode list = rows.get("listCards-due-filter");
        Queue<JsonNode> exchanges = new ConcurrentLinkedQueue<>();
        enqueueWithRetry(exchanges, get);
        enqueueWithRetry(exchanges, list);
        JsonNode create = rows.get("createCard-success");
        JsonNode comment = rows.get("addComment-success");
        JsonNode update = rows.get("updateCard-success");
        enqueueWithRetry(exchanges, create);
        enqueueWithRetry(exchanges, comment);
        enqueueRetryAt(exchanges, update, 1);
        AtomicReference<Throwable> handlerFailure = new AtomicReference<>();
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext(
                "/1/",
                exchange -> {
                    try {
                        respond(exchange, exchanges.remove());
                    } catch (Exception | AssertionError error) {
                        handlerFailure.compareAndSet(null, error);
                        reply(exchange, 400, "{}");
                    }
                });
        server.start();
        try {
            String endpoint = "http://127.0.0.1:" + server.getAddress().getPort() + "/1";
            TrelloClient connector =
                    new TrelloClient(
                            endpoint,
                            0,
                            call ->
                                    new TrelloCredentials(
                                            new SecretString(ConnectorConformanceTest.API_KEY),
                                            new SecretString(ConnectorConformanceTest.TOKEN)),
                            new ProviderHttpClient(
                                    Duration.ofSeconds(12), AddressPolicy.LOOPBACK_ONLY));
            List<Flow<?>> flows = TrelloWorker.flows(connector);
            Registry registry = new Registry(flows);
            String address =
                    System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
            FutureTask<Void> serving;
            try (BlobCache cache =
                            BlobCache.open(
                                    new BlobCacheConfig(
                                            directory.resolve("blobs").toString(), 16L << 20));
                    Client client = new Client(registry, cache, new ClientOptions(address))) {
                try (Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
                    serving =
                            new FutureTask<>(
                                    () -> {
                                        worker.start();
                                        return null;
                                    });
                    new Thread(serving, "trello-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    check(
                            client,
                            registered(flows, GetCardFlow.class),
                            GetCardInput.class,
                            Card.class,
                            get);
                    check(
                            client,
                            registered(flows, ListCardsFlow.class),
                            ListCardsInput.class,
                            ListCardsOutput.class,
                            list);
                    check(
                            client,
                            registered(flows, CreateCardFlow.class),
                            CreateCardInput.class,
                            CreateCardOutput.class,
                            create);
                    check(
                            client,
                            registered(flows, AddCommentFlow.class),
                            AddCommentInput.class,
                            AddCommentOutput.class,
                            comment);
                    check(
                            client,
                            registered(flows, UpdateCardFlow.class),
                            UpdateCardInput.class,
                            UpdateCardOutput.class,
                            update);
                }
                serving.get(30, TimeUnit.SECONDS);
            }
            assertNull(handlerFailure.get());
            assertTrue(exchanges.isEmpty(), "unconsumed Trello exchanges");
        } finally {
            server.stop(0);
        }
    }

    private static Map<String, JsonNode> readScenarios() throws IOException {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE", ConnectorConformanceTest.FIXTURE);
        Map<String, JsonNode> rows = new HashMap<>();
        for (JsonNode row :
                TrelloClient.JSON.readTree(Paths.get(fixture).toFile()).required("scenarios"))
            rows.put(row.required("name").asText(), row);
        return rows;
    }

    private static void enqueueWithRetry(Queue<JsonNode> exchanges, JsonNode row) {
        enqueueRetryAt(exchanges, row, 0);
    }

    private static void enqueueRetryAt(
            Queue<JsonNode> exchanges, JsonNode row, int failedExchange) {
        JsonNode recorded = row.required("exchanges");
        for (int index = 0; index < failedExchange; index++) exchanges.add(recorded.get(index));
        ObjectNode refused = recorded.get(failedExchange).deepCopy();
        refused.put("status", 503);
        refused.put("body", "{}");
        exchanges.add(refused);
        recorded.forEach(exchanges::add);
    }

    private static void respond(HttpExchange request, JsonNode row) throws IOException {
        assertEquals(row.required("method").asText(), request.getRequestMethod());
        assertEquals("/1" + row.required("path").asText(), request.getRequestURI().getPath());
        Map<String, List<String>> parameters = new TreeMap<>();
        row.path("query")
                .fields()
                .forEachRemaining(
                        parameter -> {
                            List<String> values = new ArrayList<>();
                            parameter.getValue().forEach(value -> values.add(value.asText()));
                            parameters.put(parameter.getKey(), values);
                        });
        String query = ProviderHttp.encodeQueryValues(parameters);
        assertEquals(query.isEmpty() ? null : query, request.getRequestURI().getRawQuery());
        row.required("requestHeaders")
                .fields()
                .forEachRemaining(
                        entry ->
                                assertEquals(
                                        entry.getValue().get(0).asText(),
                                        request.getRequestHeaders().getFirst(entry.getKey())));
        if (row.has("requestBody"))
            assertEquals(
                    row.required("requestBody"),
                    TrelloClient.JSON.readTree(request.getRequestBody()));
        reply(request, row.required("status").asInt(), row.required("body").asText());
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
        return flows.stream()
                .filter(type::isInstance)
                .map(type::cast)
                .findFirst()
                .orElseThrow(AssertionError::new);
    }

    private static <I, O> void check(
            Client client, Flow<I> flow, Class<I> inputType, Class<O> outputType, JsonNode row)
            throws Exception {
        String id = "trello-" + UUID.randomUUID();
        client.startFlow(flow, id, TrelloClient.JSON.treeToValue(row.required("input"), inputType));
        FlowResult result = client.waitForFlow(id, Duration.ofSeconds(40));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        JsonNode output =
                TrelloClient.JSON.readTree(
                        TrelloClient.JSON.writeValueAsBytes(result.getSingleOutput(outputType)));
        assertTrue(
                row.required("expected")
                        .required("output")
                        .equals(
                                (expected, actual) ->
                                        expected.isNumber() && actual.isNumber()
                                                ? expected.decimalValue()
                                                        .compareTo(actual.decimalValue())
                                                : expected.equals(actual) ? 0 : 1,
                                output),
                output::toString);
    }
}
