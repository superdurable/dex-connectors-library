// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.niutrans;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;

@Tag("dex-dev")
class TranslateTextFlowTest {

    @TempDir Path directory;

    @org.junit.jupiter.params.ParameterizedTest
    @org.junit.jupiter.params.provider.ValueSource(booleans = {false, true})
    void retriesTranslateText(boolean useWorkerEnvironment) throws Exception {
        try (Fixture api = new Fixture("translateText", useWorkerEnvironment)) {
            TranslateTextOutput page =
                    read(
                            new TranslateTextFlow(api.client.translateText()),
                            new TranslateTextFlow.TranslateTextRequest(
                                    api.scenario.path("input").path("text").asText(),
                                    api.scenario.path("input").path("from").asText(),
                                    api.scenario.path("input").path("to").asText()),
                            TranslateTextOutput.class);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    new ObjectMapper().readTree(new ObjectMapper().writeValueAsBytes(page)));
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
                new Thread(serving, "niutrans-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "niutrans-" + UUID.randomUUID();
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
        final NiuTransClient client;

        final JsonNode scenario;

        Fixture(String operation, boolean useWorkerEnvironment) throws Exception {
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/niutrans/scenarios.json");
            JsonNode recorded =
                    new ObjectMapper().readTree(Paths.get(path).toFile()).path("scenarios");
            scenario =
                    java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
                            .filter(s -> s.path("name").asText().equals(operation + "-translated"))
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            if (useWorkerEnvironment) {
                Map<String, String> environment = new HashMap<>();
                environment.put("NIUTRANS_BASE_URL", origin);
                environment.put("NIUTRANS_API_KEY", "test-translation-api-key");
                client = NiuTransWorker.clientFromEnvironment(environment);
            } else {
                client = NiuTransClient.fromProject(exampleProject(origin), "niutrans");
            }
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                JsonNode recorded = scenario.path("exchanges").get(0);
                assertEquals("POST", exchange.getRequestMethod());
                assertEquals(recorded.path("path").asText(), exchange.getRequestURI().toString());
                assertEquals(
                        "application/x-www-form-urlencoded",
                        exchange.getRequestHeaders().getFirst("Content-Type"));
                java.io.ByteArrayOutputStream buffer = new java.io.ByteArrayOutputStream();
                byte[] chunk = new byte[1024];
                int count;
                while ((count = exchange.getRequestBody().read(chunk)) != -1)
                    buffer.write(chunk, 0, count);
                Map<String, List<String>> form =
                        ConnectorConformanceTest.decodeForm(buffer.toByteArray());
                JsonNode reference = recorded.get("form");
                assertEquals(reference, new ObjectMapper().valueToTree(form));
                int status = sent.incrementAndGet() == 1 ? 503 : 200;
                String body = scenario.path("exchanges").get(0).path("body").asText();
                byte[] bytes = body.getBytes(java.nio.charset.StandardCharsets.UTF_8);
                if (recorded.path("headers").has("Link"))
                    exchange.getResponseHeaders()
                            .add("Link", recorded.path("headers").get("Link").asText());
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
        Scope scope = new Scope("niutrans-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("api_key", "test-translation-api-key");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("niutrans", "niutrans"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "niutrans",
                        "niutrans",
                        "github.com/superdurable/dex-connectors-library/connectors/niutrans/go",
                        "niutrans",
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
