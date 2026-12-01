// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;

@Tag("dex-dev")
class PipedriveWorkerTest {
    @TempDir Path directory;

    @Test
    void queriesRetryAndReturnTheRecordedProviderData() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/pipedrive/scenarios.json");
        Map<String, JsonNode> rows = new HashMap<>();
        for (JsonNode row :
                PipedriveClient.JSON.readTree(Paths.get(fixture).toFile()).required("scenarios")) {
            String operation = row.required("operation").asText();
            if (row.required("name").asText().equals(operation + "-success"))
                rows.put(operation, row);
        }
        assertNotNull(rows.get("getObject"));
        assertNotNull(rows.get("searchObjects"));
        assertNotNull(rows.get("listObjects"));
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        Map<String, AtomicInteger> requests = new HashMap<>();
        for (String operation : Arrays.asList("getObject", "searchObjects", "listObjects")) {
            AtomicInteger attempts = new AtomicInteger();
            requests.put(operation, attempts);
            bindReply(server, rows.get(operation).required("exchanges").get(0), attempts);
        }
        server.start();
        try {
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            List<Flow<?>> flows =
                    PipedriveWorker.flows(
                            PipedriveClient.fromProject(project(origin), "pipedrive"));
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
                    new Thread(serving, "pipedrive-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    check(
                            client,
                            registered(flows, GetObjectFlow.class),
                            GetObjectInput.class,
                            CRMObject.class,
                            rows.get("getObject"));
                    check(
                            client,
                            registered(flows, SearchObjectsFlow.class),
                            SearchObjectsInput.class,
                            ObjectPage.class,
                            rows.get("searchObjects"));
                    check(
                            client,
                            registered(flows, ListObjectsFlow.class),
                            ListObjectsInput.class,
                            ObjectPage.class,
                            rows.get("listObjects"));
                }
                serving.get(30, TimeUnit.SECONDS);
            }
            requests.forEach((operation, attempts) -> assertEquals(2, attempts.get(), operation));
        } finally {
            server.stop(0);
        }
    }

    private static void bindReply(HttpServer server, JsonNode exchange, AtomicInteger attempts) {
        Map<String, List<String>> parameters = new TreeMap<>();
        exchange.path("query")
                .fields()
                .forEachRemaining(
                        parameter -> {
                            List<String> values = new ArrayList<>();
                            parameter.getValue().forEach(value -> values.add(value.asText()));
                            parameters.put(parameter.getKey(), values);
                        });
        String query = ProviderHttp.encodeQueryValues(parameters);
        String path = exchange.required("path").asText();
        server.createContext(
                path,
                request -> {
                    assertEquals(path, request.getRequestURI().getPath());
                    assertEquals("GET", request.getRequestMethod());
                    assertEquals(
                            "application/json", request.getRequestHeaders().getFirst("Accept"));
                    assertEquals(
                            ConnectorConformanceTest.TOKEN,
                            request.getRequestHeaders().getFirst("x-api-token"));
                    assertEquals(
                            query.isEmpty() ? null : query, request.getRequestURI().getRawQuery());
                    if (attempts.incrementAndGet() == 1) {
                        reply(request, 503, "{}");
                    } else {
                        reply(
                                request,
                                exchange.required("status").asInt(),
                                exchange.required("body").asText());
                    }
                });
    }

    private static void reply(HttpExchange exchange, int status, String body) throws IOException {
        byte[] response = body.getBytes(StandardCharsets.UTF_8);
        exchange.getResponseHeaders().set("Content-Type", "application/json");
        exchange.sendResponseHeaders(status, response.length);
        try (OutputStream output = exchange.getResponseBody()) {
            output.write(response);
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
            Client client, Flow<I> flow, Class<I> input, Class<O> output, JsonNode row)
            throws Exception {
        String id = "pipedrive-" + UUID.randomUUID();
        client.startFlow(flow, id, PipedriveClient.JSON.treeToValue(row.required("input"), input));
        FlowResult result = client.waitForFlow(id, Duration.ofSeconds(40));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        JsonNode value =
                PipedriveClient.JSON.readTree(
                        PipedriveClient.JSON.writeValueAsBytes(result.getSingleOutput(output)));
        assertEquals(row.required("expected").required("output"), value);
    }

    private static LoadedProject project(String origin) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("pipedrive-example", "preview");
        ObjectNode credentials =
                PipedriveClient.JSON
                        .createObjectNode()
                        .put("auth_method", "api-token")
                        .put("api_token", ConnectorConformanceTest.TOKEN);
        new ConnectionStore(objects, scope)
                .replaceCredential(
                        new ConnectionKey("pipedrive", "pipedrive"),
                        0,
                        new CredentialMaterial(credentials, null, "api-token"));
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "pipedrive",
                        "pipedrive",
                        "github.com/superdurable/dex-connectors-library/connectors/pipedrive/go",
                        "pipedrive",
                        PipedriveClient.JSON.createObjectNode().put("endpoint", origin),
                        "api-token",
                        "");
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        Configuration configured =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(configured.getRevision()), null);
    }
}
