// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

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
class AsanaFlowTest {

    @TempDir Path directory;

    @Test
    void retriesGetTask() throws Exception {
        verifyExample(
                "getTask",
                client -> new GetTaskFlow(client.getTask()),
                GetTaskInput.class,
                Task.class);
    }

    @Test
    void retriesUpdateTask() throws Exception {
        verifyExample(
                "updateTask",
                client -> new UpdateTaskFlow(client.updateTask()),
                UpdateTaskInput.class,
                UpdateTaskOutput.class);
    }

    @Test
    void recoversCreateTask() throws Exception {
        verifyExample(
                "createTask",
                client -> new CreateTaskFlow(client.createTask()),
                CreateTaskInput.class,
                CreateTaskOutput.class);
    }

    @Test
    void recoversAddComment() throws Exception {
        verifyExample(
                "addComment",
                client -> new AddCommentFlow(client.addComment()),
                AddCommentInput.class,
                AddCommentOutput.class);
    }

    @Test
    void retriesListTasks() throws Exception {
        verifyExample(
                "listTasks",
                client -> new ListTasksFlow(client.listTasks()),
                ListTasksInput.class,
                ListTasksOutput.class);
    }

    private <I, O> void verifyExample(
            String operation, Function<AsanaClient, Flow<I>> flow, Class<I> input, Class<O> output)
            throws Exception {
        try (Fixture api = new Fixture(operation)) {
            O result =
                    runFlow(
                            flow.apply(api.client),
                            AsanaClient.JSON.treeToValue(api.scenario.required("input"), input),
                            output);
            JsonNode expected = api.scenario.path("expected").path("output");
            JsonNode actual = AsanaClient.JSON.readTree(AsanaClient.JSON.writeValueAsBytes(result));
            assertTrue(
                    expected.equals(AsanaFlowTest::compareJsonValues, actual),
                    () -> "Expected " + expected + " but received " + actual);
            assertEquals(api.exchangeCount(), api.sent.get());
        }
    }

    private static int compareJsonValues(JsonNode left, JsonNode right) {
        if (left.isNumber() && right.isNumber())
            return left.decimalValue().compareTo(right.decimalValue());
        return left.equals(right) ? 0 : 1;
    }

    private <I, O> O runFlow(Flow<I> flow, I input, Class<O> output) throws Exception {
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
                new Thread(serving, "asana-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(15));
                String flowId = "asana-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(15));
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
        final AsanaClient client;

        final JsonNode scenario;

        Fixture(String operation) throws Exception {
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/asana/scenarios.json");
            JsonNode recorded =
                    AsanaClient.JSON.readTree(Paths.get(path).toFile()).path("scenarios");
            String scenarioName;
            switch (operation) {
                case "createTask":
                case "addComment":
                    scenarioName = operation + "-recover-accepted-id";
                    break;
                case "getTask":
                    scenarioName = "getTask_found";
                    break;
                case "updateTask":
                    scenarioName = "updateTask-fields-after-move-status-503-then-success";
                    break;
                case "listTasks":
                    scenarioName = "listTasks_listed_page";
                    break;
                default:
                    throw new AssertionError(operation);
            }
            scenario =
                    java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
                            .filter(s -> s.path("name").asText().equals(scenarioName))
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            client = AsanaClient.fromProject(exampleProject(origin + "/api/1.0"), "asana");
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                JsonNode requests = scenario.required("exchanges");
                int index = sent.getAndIncrement();
                assertTrue(index < exchangeCount(), "unexpected extra provider request");
                JsonNode recorded = requests.get(index % requests.size());
                assertEquals(recorded.required("method").asText(), exchange.getRequestMethod());
                assertEquals("application/json", exchange.getRequestHeaders().getFirst("Accept"));
                assertEquals(
                        "/api/1.0" + recorded.path("path").asText(),
                        exchange.getRequestURI().getRawPath());
                assertEquals(
                        recorded.path("requestHeaders").path("Authorization").get(0).asText(),
                        exchange.getRequestHeaders().getFirst("Authorization"));
                assertNull(exchange.getRequestHeaders().getFirst("Idempotency-Key"));
                if (recorded.has("requestBody")) {
                    assertEquals(
                            "application/json",
                            exchange.getRequestHeaders().getFirst("Content-Type"));
                    assertEquals(
                            recorded.get("requestBody"),
                            AsanaClient.JSON.readTree(exchange.getRequestBody()));
                } else assertEquals(-1, exchange.getRequestBody().read());
                StringJoiner query = new StringJoiner("&");
                recorded.path("query")
                        .fields()
                        .forEachRemaining(field -> {
                            try {
                                query.add(
                                        field.getKey()
                                                + "="
                                                + java.net.URLEncoder.encode(
                                                                field.getValue().get(0).asText(),
                                                                "UTF-8")
                                                        .replace("*", "%2A")
                                                        .replace("%7E", "~"));
                            } catch (UnsupportedEncodingException impossible) {
                                throw new AssertionError(impossible);
                            }
                        });
                assertEquals(
                        query.length() == 0 ? null : query.toString(),
                        exchange.getRequestURI().getRawQuery());
                int status =
                        !scenario.has("intermediate") && index == requests.size() - 1
                                ? 503
                                : recorded.required("status").asInt();
                String body = recorded.path("body").asText();
                byte[] bytes = body.getBytes(java.nio.charset.StandardCharsets.UTF_8);
                recorded.path("headers")
                        .fields()
                        .forEachRemaining(entry ->
                                exchange.getResponseHeaders()
                                        .set(entry.getKey(), entry.getValue().asText()));
                exchange.sendResponseHeaders(status, bytes.length);
                exchange.getResponseBody().write(bytes);
            } finally {
                exchange.close();
            }
        }

        int exchangeCount() {
            return scenario.required("exchanges").size() * (scenario.has("intermediate") ? 1 : 2);
        }

        public void close() {
            server.stop(0);
        }
    }

    static LoadedProject exampleProject(String baseUrl) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("asana-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("access_token", "asana-access-token");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("asana", "asana"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "asana",
                        "asana",
                        "github.com/superdurable/dex-connectors-library/connectors/asana/go",
                        "asana",
                        json.createObjectNode()
                                .put("endpoint", baseUrl)
                                .put("pollInterval", 0)
                                .put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
