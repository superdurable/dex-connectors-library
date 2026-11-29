// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.figma;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.io.UnsupportedEncodingException;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.function.Function;

@Tag("dex-dev")
class FileFlowTest {

    @TempDir Path directory;

    @Test
    void retriesGetFile() throws Exception {
        verifyExample(
                "getFile",
                client -> new GetFileFlow(client.getFile()),
                GetFileInput.class,
                File.class);
    }

    @Test
    void retriesGetFileComments() throws Exception {
        verifyExample(
                "getFileComments",
                client -> new GetFileCommentsFlow(client.getFileComments()),
                GetFileCommentsInput.class,
                FileComments.class);
    }

    @Test
    void retriesGetFileNodes() throws Exception {
        verifyExample(
                "getFileNodes",
                client -> new GetFileNodesFlow(client.getFileNodes()),
                GetFileNodesInput.class,
                FileNodes.class);
    }

    private <I, O> void verifyExample(
            String operation, Function<FigmaClient, Flow<I>> flow, Class<I> input, Class<O> output)
            throws Exception {
        try (Fixture api = new Fixture(operation)) {
            O result =
                    read(
                            flow.apply(api.client),
                            FigmaClient.JSON.treeToValue(api.scenario.required("input"), input),
                            output);
            JsonNode expected = api.scenario.path("expected").path("output");
            JsonNode actual = FigmaClient.JSON.readTree(FigmaClient.JSON.writeValueAsBytes(result));
            assertTrue(
                    expected.equals(FileFlowTest::compareJsonValues, actual),
                    () -> "Expected " + expected + " but received " + actual);
            assertEquals(2, api.sent.get());
        }
    }

    private static int compareJsonValues(JsonNode left, JsonNode right) {
        if (left.isNumber() && right.isNumber())
            return left.decimalValue().compareTo(right.decimalValue());
        return left.equals(right) ? 0 : 1;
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
                new Thread(serving, "figma-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "figma-" + UUID.randomUUID();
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
        final FigmaClient client;

        final JsonNode scenario;

        Fixture(String operation) throws Exception {
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/figma/scenarios.json");
            JsonNode recorded =
                    FigmaClient.JSON.readTree(Paths.get(path).toFile()).path("scenarios");
            String scenarioName =
                    operation.equals("getFile")
                            ? "getFile-raw-document-numbers"
                            : operation.equals("getFileNodes")
                                    ? "getFileNodes-document-numbers"
                                    : operation + "-success";
            scenario =
                    java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
                            .filter(s -> s.path("name").asText().equals(scenarioName))
                            .findFirst()
                            .get();
            if (operation.equals("getFileNodes")) addPreciseCoordinate(scenario);
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            client = FigmaClient.fromProject(exampleProject(origin + "/v1"), "figma");
            server.createContext("/", this::answer);
            server.start();
        }

        // Exercise a coordinate beyond binary64 precision through both Dex serialization
        // boundaries.
        private static void addPreciseCoordinate(JsonNode scenario) throws IOException {
            java.math.BigDecimal coordinate =
                    new java.math.BigDecimal("0.12345678901234567890123456789");
            ObjectNode exchange = (ObjectNode) scenario.required("exchanges").required(0);
            JsonNode body = FigmaClient.JSON.readTree(exchange.required("body").textValue());
            ((ObjectNode) body.requiredAt("/nodes/0:1/document")).put("coordinate", coordinate);
            exchange.put("body", FigmaClient.JSON.writeValueAsString(body));
            ((ObjectNode) scenario.requiredAt("/expected/output/nodes/0:1/document"))
                    .put("coordinate", coordinate);
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                JsonNode recorded = scenario.path("exchanges").get(0);
                assertEquals("GET", exchange.getRequestMethod());
                assertEquals(recorded.path("path").asText(), exchange.getRequestURI().getRawPath());
                assertEquals(
                        recorded.path("requestHeaders").path("X-Figma-Token").get(0).asText(),
                        exchange.getRequestHeaders().getFirst("X-Figma-Token"));
                StringJoiner query = new StringJoiner("&");
                recorded.path("query")
                        .fields()
                        .forEachRemaining(field -> {
                            try {
                                query.add(
                                        field.getKey()
                                                + "="
                                                + java.net.URLEncoder.encode(
                                                        field.getValue().get(0).asText(), "UTF-8"));
                            } catch (UnsupportedEncodingException impossible) {
                                throw new AssertionError(impossible);
                            }
                        });
                assertEquals(
                        query.length() == 0 ? null : query.toString(),
                        exchange.getRequestURI().getRawQuery());
                int status = sent.incrementAndGet() == 1 ? 503 : 200;
                String body = scenario.path("exchanges").get(0).path("body").asText();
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

    static LoadedProject exampleProject(String baseUrl) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("figma-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("api_key", "test-secret-key");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("figma", "figma"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "figma",
                        "figma",
                        "github.com/superdurable/dex-connectors-library/connectors/figma/go",
                        "figma",
                        json.createObjectNode()
                                .put("baseUrl", baseUrl)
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
