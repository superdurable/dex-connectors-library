// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webflow;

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
class CmsFlowTest {

    @TempDir Path directory;

    @Test
    void retriesListCollections() throws Exception {
        verifyExample(
                "listCollections",
                client -> new ListCollectionsFlow(client.listCollections()),
                ListCollectionsFlow.ListCollectionsRequest.class,
                ListCollectionsOutput.class);
    }

    @Test
    void retriesGetCollection() throws Exception {
        verifyExample(
                "getCollection",
                client -> new GetCollectionFlow(client.getCollection()),
                GetCollectionFlow.GetCollectionRequest.class,
                GetCollectionOutput.class);
    }

    @Test
    void retriesListCollectionItems() throws Exception {
        verifyExample(
                "listCollectionItems",
                client -> new ListCollectionItemsFlow(client.listCollectionItems()),
                ListCollectionItemsFlow.ListCollectionItemsRequest.class,
                ListCollectionItemsOutput.class);
    }

    @Test
    void retriesGetCollectionItem() throws Exception {
        verifyExample(
                "getCollectionItem",
                client -> new GetCollectionItemFlow(client.getCollectionItem()),
                GetCollectionItemFlow.GetCollectionItemRequest.class,
                GetCollectionItemOutput.class);
    }

    @Test
    void retriesListLiveCollectionItems() throws Exception {
        verifyExample(
                "listLiveCollectionItems",
                client -> new ListLiveCollectionItemsFlow(client.listLiveCollectionItems()),
                ListLiveCollectionItemsFlow.ListLiveCollectionItemsRequest.class,
                ListCollectionItemsOutput.class);
    }

    @Test
    void retriesGetLiveCollectionItem() throws Exception {
        verifyExample(
                "getLiveCollectionItem",
                client -> new GetLiveCollectionItemFlow(client.getLiveCollectionItem()),
                GetLiveCollectionItemFlow.GetLiveCollectionItemRequest.class,
                GetCollectionItemOutput.class);
    }

    private <I, O> void verifyExample(
            String operation,
            Function<WebflowClient, Flow<I>> flow,
            Class<I> input,
            Class<O> output)
            throws Exception {
        try (Fixture api = new Fixture(operation)) {
            O result =
                    read(
                            flow.apply(api.client),
                            WebflowClient.JSON.treeToValue(api.scenario.required("input"), input),
                            output);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    WebflowClient.JSON.readTree(WebflowClient.JSON.writeValueAsBytes(result)));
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
                new Thread(serving, "webflow-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "webflow-" + UUID.randomUUID();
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
        final WebflowClient client;

        final JsonNode scenario;

        Fixture(String operation) throws Exception {
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/webflow/scenarios.json");
            JsonNode recorded =
                    new ObjectMapper().readTree(Paths.get(path).toFile()).path("scenarios");
            String scenarioName =
                    operation.equals("getCollection")
                            ? "getCollection-wide-integer"
                            : operation + "-success";
            scenario =
                    java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
                            .filter(s -> s.path("name").asText().equals(scenarioName))
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            client = WebflowClient.fromProject(exampleProject(origin + "/v2"), "webflow");
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                JsonNode recorded = scenario.path("exchanges").get(0);
                assertEquals("GET", exchange.getRequestMethod());
                assertEquals(recorded.path("path").asText(), exchange.getRequestURI().getRawPath());
                assertEquals(
                        recorded.path("requestHeaders").path("Authorization").get(0).asText(),
                        exchange.getRequestHeaders().getFirst("Authorization"));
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
        Scope scope = new Scope("webflow-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("site_token", "test-token");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("webflow", "webflow"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "webflow",
                        "webflow",
                        "github.com/superdurable/dex-connectors-library/connectors/webflow/go",
                        "webflow",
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
