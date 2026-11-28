// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cainiao;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;

@Tag("dex-dev")
class WaybillFlowTest {

    @TempDir Path directory;

    private static final ObjectMapper JSON = new ObjectMapper();

    static JsonNode found() throws IOException {
        Path fixture =
                Paths.get(
                        System.getenv()
                                .getOrDefault(
                                        "CONNECTOR_CONFORMANCE_FIXTURE",
                                        "../../../conformance/connectors/cainiao/scenarios.json"));
        for (JsonNode scenario : JSON.readTree(fixture.toFile()).get("scenarios")) {
            if ("queryWaybillTrace-found".equals(scenario.path("name").asText())) return scenario;
        }
        throw new AssertionError("Missing successful tracking fixture");
    }

    @Test
    void retriesWaybillQuery() throws Exception {
        try (Fixture api = new Fixture()) {
            JsonNode scenario = found();
            WaybillTrace trace =
                    read(
                            new QueryWaybillTraceFlow(api.client.queryWaybillTrace()),
                            JSON.treeToValue(
                                    scenario.get("input"),
                                    QueryWaybillTraceFlow.WaybillRequest.class),
                            WaybillTrace.class);
            assertEquals(scenario.path("expected").get("output"), JSON.valueToTree(trace));
            assertEquals(2, api.sent.get());
        }
    }

    private <I, O> O read(Flow<I> flow, I input, Class<O> output) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        directory.resolve("blobs").toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address))) {
            FutureTask<Void> serving;
            O value;
            try (Worker worker =
                    new Worker(
                            registry,
                            cache,
                            WorkerOptions.newBuilder().serverAddress(address).build())) {
                serving =
                        new FutureTask<>(() -> {
                            worker.start();
                            return null;
                        });
                new Thread(serving, "cainiao-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "cainiao-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                value = result.getSingleOutput(output);
            }
            serving.get(30, TimeUnit.SECONDS);
            return value;
        }
    }

    static final class Fixture implements AutoCloseable {
        final java.util.concurrent.atomic.AtomicInteger sent =
                new java.util.concurrent.atomic.AtomicInteger();
        final com.sun.net.httpserver.HttpServer server;
        final CainiaoClient client;

        Fixture() throws Exception {
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort() + "/router/rest";
            client = CainiaoClient.fromProject(exampleProject(origin), "cainiao");
            server.createContext("/router/rest", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                JsonNode exchangeFixture = found().get("exchanges").get(0);
                assertEquals(exchangeFixture.path("method").asText(), exchange.getRequestMethod());
                assertEquals(
                        exchangeFixture.path("path").asText(), exchange.getRequestURI().getPath());
                int status = sent.incrementAndGet() == 1 ? 503 : 200;
                String body = exchangeFixture.get("body").asText();
                byte[] bytes = body.getBytes(java.nio.charset.StandardCharsets.UTF_8);
                exchange.sendResponseHeaders(status, bytes.length);
                exchange.getResponseBody().write(bytes);
            } finally {
                exchange.close();
            }
        }

        public void close() {
            server.stop(0);
        }
    }

    static LoadedProject exampleProject(String origin) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("cainiao-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("appKey", "123456")
                        .put("appSecret", "secretKey")
                        .put("sessionKey", "sessionToken");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("cainiao", "cainiao"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "cainiao",
                        "cainiao",
                        "github.com/superdurable/dex-connectors-library/connectors/cainiao/go",
                        "cainiao",
                        json.createObjectNode()
                                .put("baseUrl", origin)
                                .put("timeout", 0)
                                .put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
