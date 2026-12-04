// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rabbitmq;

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
class RabbitMQFlowTest {

    @TempDir Path directory;

    @Test
    void retryPublishMessage() throws Exception {
        try (Fixture api = new Fixture("publishMessage-published")) {
            PublishedMessage value =
                    read(
                            new PublishMessageFlow(api.client.publishMessage()),
                            RabbitMQClient.JSON.treeToValue(
                                    api.scenario.required("input"), PublishMessageInput.class),
                            PublishedMessage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    RabbitMQClient.JSON.readTree(RabbitMQClient.JSON.writeValueAsBytes(value)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetQueueMetrics() throws Exception {
        try (Fixture api = new Fixture("getQueueMetrics-found")) {
            QueueMetrics value =
                    read(
                            new GetQueueMetricsFlow(api.client.getQueueMetrics()),
                            RabbitMQClient.JSON.treeToValue(
                                    api.scenario.required("input"), GetQueueMetricsInput.class),
                            QueueMetrics.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    RabbitMQClient.JSON.readTree(RabbitMQClient.JSON.writeValueAsBytes(value)));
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
                        new FutureTask<>(
                                () -> {
                                    worker.start();
                                    return null;
                                });
                new Thread(serving, "rabbitmq-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "rabbitmq-" + UUID.randomUUID();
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
        final RabbitMQClient client;

        final JsonNode scenario;

        Fixture(String operation) throws Exception {
            String fixture =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/rabbitmq/scenarios.json");
            scenario =
                    java.util.stream.StreamSupport.stream(
                                    RabbitMQClient.JSON
                                            .readTree(Paths.get(fixture).toFile())
                                            .required("scenarios")
                                            .spliterator(),
                                    false)
                            .filter(row -> operation.equals(row.required("name").asText()))
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            client = RabbitMQClient.fromProject(exampleProject(origin), "rabbitmq");
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                assertEquals(
                        "Basic b2JzZXJ2ZXI6c2FtcGxlLXBhc3N3b3Jk",
                        exchange.getRequestHeaders().getFirst("Authorization"));
                int attempt = sent.incrementAndGet();
                JsonNode recorded = scenario.required("exchanges").required(0);
                int status = attempt == 1 ? 503 : recorded.required("status").asInt();
                assertEquals(recorded.required("method").asText(), exchange.getRequestMethod());
                assertEquals(
                        recorded.required("path").asText(), exchange.getRequestURI().getPath());
                assertEquals(
                        "GET".equals(exchange.getRequestMethod())
                                ? "/api/queues/%2F/work"
                                : "/api/exchanges/%2F/amq.direct/publish",
                        exchange.getRequestURI().getRawPath());
                if (recorded.has("requestBody")) {
                    java.io.ByteArrayOutputStream body = new java.io.ByteArrayOutputStream();
                    byte[] buffer = new byte[4096];
                    int length;
                    while ((length = exchange.getRequestBody().read(buffer)) != -1)
                        body.write(buffer, 0, length);
                    assertEquals(
                            recorded.required("requestBody"),
                            RabbitMQClient.JSON.readTree(body.toByteArray()));
                }
                Map<String, List<String>> params = new TreeMap<>();
                String query = exchange.getRequestURI().getRawQuery();
                if (query != null) {
                    for (String pair : query.split("&")) {
                        String[] parts = pair.split("=", 2);
                        params.computeIfAbsent(parts[0], k -> new ArrayList<>()).add(parts[1]);
                    }
                }
                assertEquals(
                        recorded.has("query")
                                ? recorded.get("query")
                                : RabbitMQClient.JSON.createObjectNode(),
                        RabbitMQClient.JSON.valueToTree(params));
                String body = recorded.required("body").asText();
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
        Scope scope = new Scope("rabbitmq-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("username", "observer")
                        .put("password", "sample-password");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("rabbitmq", "rabbitmq"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "rabbitmq",
                        "rabbitmq",
                        "github.com/superdurable/dex-connectors-library/connectors/rabbitmq/go",
                        "rabbitmq",
                        json.createObjectNode()
                                .put("managementUrl", origin)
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
