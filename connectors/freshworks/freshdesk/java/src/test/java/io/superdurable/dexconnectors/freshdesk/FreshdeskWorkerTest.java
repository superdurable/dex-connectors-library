// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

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
class FreshdeskWorkerTest {
    @TempDir Path directory;

    @Test
    void readsAndSearchesTicketsAfterProviderRetry() throws Exception {
        Map<String, JsonNode> rows = readScenarios();
        JsonNode get = rows.get("getTicket-found");
        JsonNode search = rows.get("searchTickets-searched");
        Queue<JsonNode> exchanges = new ConcurrentLinkedQueue<>();
        enqueueWithRetry(exchanges, get);
        enqueueWithRetry(exchanges, search);
        AtomicReference<Throwable> handlerFailure = new AtomicReference<>();
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext(
                "/api/v2/",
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
            String endpoint = "http://127.0.0.1:" + server.getAddress().getPort() + "/api/v2";
            FreshdeskClient connector =
                    new FreshdeskClient(
                            endpoint,
                            0,
                            call -> new SecretString(ConnectorConformanceTest.TOKEN),
                            new ProviderHttpClient(
                                    Duration.ofSeconds(12), AddressPolicy.LOOPBACK_ONLY));
            List<Flow<?>> flows = FreshdeskWorker.flows(connector);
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
                    new Thread(serving, "freshdesk-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    check(
                            client,
                            registered(flows, GetTicketFlow.class),
                            GetTicketInput.class,
                            TicketDetails.class,
                            get);
                    check(
                            client,
                            registered(flows, SearchTicketsFlow.class),
                            SearchTicketsInput.class,
                            SearchTicketsOutput.class,
                            search);
                }
                serving.get(30, TimeUnit.SECONDS);
            }
            assertNull(handlerFailure.get());
            assertTrue(exchanges.isEmpty(), "unconsumed Freshdesk exchanges");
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
                FreshdeskClient.JSON.readTree(Paths.get(fixture).toFile()).required("scenarios"))
            rows.put(row.required("name").asText(), row);
        return rows;
    }

    private static void enqueueWithRetry(Queue<JsonNode> exchanges, JsonNode row) {
        JsonNode recorded = row.required("exchanges");
        ObjectNode refused = recorded.get(0).deepCopy();
        refused.put("status", 503);
        refused.put("body", "{}");
        exchanges.add(refused);
        recorded.forEach(exchanges::add);
    }

    private static void respond(HttpExchange request, JsonNode row) throws IOException {
        assertEquals(row.required("method").asText(), request.getRequestMethod());
        assertEquals("/api/v2" + row.required("path").asText(), request.getRequestURI().getPath());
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
                    FreshdeskClient.JSON.readTree(request.getRequestBody()));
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
        String id = "freshdesk-" + UUID.randomUUID();
        client.startFlow(
                flow, id, FreshdeskClient.JSON.treeToValue(row.required("input"), inputType));
        FlowResult result = client.waitForFlow(id, Duration.ofSeconds(40));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        JsonNode output =
                FreshdeskClient.JSON.readTree(
                        FreshdeskClient.JSON.writeValueAsBytes(result.getSingleOutput(outputType)));
        assertEquals(row.required("expected").required("output"), output);
    }
}
