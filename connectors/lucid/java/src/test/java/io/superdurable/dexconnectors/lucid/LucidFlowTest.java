// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lucid;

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
class LucidFlowTest {

    @TempDir Path directory;

    @org.junit.jupiter.params.ParameterizedTest
    @org.junit.jupiter.params.provider.ValueSource(booleans = {false, true})
    void retriesListDocuments(boolean useWorkerEnvironment) throws Exception {
        try (Fixture api = new Fixture("listDocuments", useWorkerEnvironment)) {
            DocumentsPage page =
                    read(
                            new ListDocumentsFlow(api.client.listDocuments()),
                            new ListDocumentsFlow.ListDocumentsRequest(
                                    api.scenario.path("input").path("pageToken").asText()),
                            DocumentsPage.class);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    new ObjectMapper().readTree(new ObjectMapper().writeValueAsBytes(page)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retriesGetDocument() throws Exception {
        try (Fixture api = new Fixture("getDocument", false)) {
            DocumentDetails page =
                    read(
                            new GetDocumentFlow(api.client.getDocument()),
                            new GetDocumentFlow.GetDocumentRequest(
                                    api.scenario.path("input").path("id").asText()),
                            DocumentDetails.class);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    new ObjectMapper().readTree(new ObjectMapper().writeValueAsBytes(page)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retriesSearchDocuments() throws Exception {
        try (Fixture api = new Fixture("searchDocuments", false)) {
            DocumentsPage page =
                    read(
                            new SearchDocumentsFlow(api.client.searchDocuments()),
                            new SearchDocumentsFlow.SearchDocumentsRequest(
                                    api.scenario.path("input").path("keywords").asText(),
                                    api.scenario.path("input").path("pageToken").asText()),
                            DocumentsPage.class);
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
                new Thread(serving, "lucid-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "lucid-" + UUID.randomUUID();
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
        final LucidClient client;

        final JsonNode scenario;

        Fixture(String operation, boolean useWorkerEnvironment) throws Exception {
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/lucid/scenarios.json");
            JsonNode recorded =
                    new ObjectMapper().readTree(Paths.get(path).toFile()).path("scenarios");
            scenario =
                    java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
                            .filter(s ->
                                    s.path("name")
                                            .asText()
                                            .equals(
                                                    operation
                                                            + (operation.equals("getDocument")
                                                                    ? "-found"
                                                                    : "-listed")))
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort() + "/v1";
            if (useWorkerEnvironment) {
                Map<String, String> environment = new HashMap<>();
                environment.put("LUCID_BASE_URL", origin);
                environment.put("LUCID_API_KEY", "sample-lucid-key");
                client = LucidWorker.clientFromEnvironment(environment);
            } else {
                client = LucidClient.fromProject(exampleProject(origin), "lucid");
            }
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                JsonNode recorded = scenario.path("exchanges").get(0);
                assertEquals(recorded.path("method").asText(), exchange.getRequestMethod());
                assertEquals("1", exchange.getRequestHeaders().getFirst("Lucid-Api-Version"));
                if (recorded.has("requestBody"))
                    assertEquals(
                            recorded.get("requestBody"),
                            new ObjectMapper().readTree(exchange.getRequestBody()));
                assertEquals(
                        "/v1" + recorded.path("path").asText(),
                        exchange.getRequestURI().getRawPath());
                assertEquals(
                        recorded.path("requestHeaders").path("Authorization").get(0).asText(),
                        exchange.getRequestHeaders().getFirst("Authorization"));
                Map<String, List<String>> query = new LinkedHashMap<>();
                if (exchange.getRequestURI().getRawQuery() != null)
                    for (String pair : exchange.getRequestURI().getRawQuery().split("&")) {
                        String[] parts = pair.split("=", 2);
                        query.computeIfAbsent(
                                        java.net.URLDecoder.decode(parts[0], "UTF-8"),
                                        ignored -> new ArrayList<>())
                                .add(java.net.URLDecoder.decode(parts[1], "UTF-8"));
                    }
                assertEquals(
                        recorded.has("query")
                                ? recorded.get("query")
                                : new ObjectMapper().createObjectNode(),
                        new ObjectMapper().valueToTree(query));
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
        Scope scope = new Scope("lucid-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("api_key", "sample-lucid-key");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("lucid", "lucid"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "lucid",
                        "lucid",
                        "github.com/superdurable/dex-connectors-library/connectors/lucid/go",
                        "lucid",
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
