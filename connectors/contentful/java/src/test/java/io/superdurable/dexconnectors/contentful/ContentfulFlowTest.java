// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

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
class ContentfulFlowTest {

    @TempDir Path directory;

    @Test
    void retriesGetEntry() throws Exception {
        verifyExample(
                "getEntry",
                client -> new GetEntryFlow(client.getEntry()),
                GetEntryInput.class,
                GetEntryOutput.class);
    }

    @Test
    void retriesListEntries() throws Exception {
        verifyExample(
                "listEntries",
                client -> new ListEntriesFlow(client.listEntries()),
                ListEntriesInput.class,
                ListEntriesOutput.class);
    }

    @Test
    void retriesGetAsset() throws Exception {
        verifyExample(
                "getAsset",
                client -> new GetAssetFlow(client.getAsset()),
                GetAssetInput.class,
                ContentfulReadOutput.class);
    }

    @Test
    void retriesListAssets() throws Exception {
        verifyExample(
                "listAssets",
                client -> new ListAssetsFlow(client.listAssets()),
                ContentfulPageInput.class,
                ContentfulReadOutput.class);
    }

    @Test
    void retriesGetContentType() throws Exception {
        verifyExample(
                "getContentType",
                client -> new GetContentTypeFlow(client.getContentType()),
                GetContentTypeInput.class,
                ContentfulReadOutput.class);
    }

    @Test
    void retriesListContentTypes() throws Exception {
        verifyExample(
                "listContentTypes",
                client -> new ListContentTypesFlow(client.listContentTypes()),
                ContentfulPageInput.class,
                ContentfulReadOutput.class);
    }

    @Test
    void retriesGetSpace() throws Exception {
        verifyExample(
                "getSpace",
                client -> new GetSpaceFlow(client.getSpace()),
                GetSpaceInput.class,
                ContentfulReadOutput.class);
    }

    @Test
    void retriesListLocales() throws Exception {
        verifyExample(
                "listLocales",
                client -> new ListLocalesFlow(client.listLocales()),
                ContentfulPageInput.class,
                ContentfulReadOutput.class);
    }

    private <I, O> void verifyExample(
            String operation,
            Function<ContentfulClient, Flow<I>> flow,
            Class<I> input,
            Class<O> output)
            throws Exception {
        try (Fixture api = new Fixture(operation)) {
            O result =
                    read(
                            flow.apply(api.client),
                            ContentfulClient.JSON.treeToValue(
                                    api.scenario.required("input"), input),
                            output);
            JsonNode expected = api.scenario.path("expected").path("output");
            JsonNode actual =
                    ContentfulClient.JSON.readTree(ContentfulClient.JSON.writeValueAsBytes(result));
            assertTrue(
                    expected.equals(ContentfulFlowTest::compareJsonValues, actual),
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
                new Thread(serving, "contentful-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(15));
                String flowId = "contentful-" + UUID.randomUUID();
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
        final ContentfulClient client;

        final JsonNode scenario;

        Fixture(String operation) throws Exception {
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/contentful/scenarios.json");
            JsonNode recorded =
                    ContentfulClient.JSON.readTree(Paths.get(path).toFile()).path("scenarios");
            String scenarioName;
            switch (operation) {
                case "listAssets":
                    scenarioName = "listAssets-signed-offset";
                    break;
                case "listLocales":
                    scenarioName = "listLocales-no-pagination";
                    break;
                default:
                    scenarioName = operation + "-success";
            }
            scenario =
                    java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
                            .filter(s -> s.path("name").asText().equals(scenarioName))
                            .findFirst()
                            .get();
            if (operation.equals("getAsset")) addPreciseDimension(scenario);
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            client = ContentfulClient.fromProject(exampleProject(origin), "contentful");
            server.createContext("/", this::answer);
            server.start();
        }

        private static void addPreciseDimension(JsonNode scenario) throws IOException {
            java.math.BigDecimal decimal =
                    new java.math.BigDecimal("0.12345678901234567890123456789");
            ObjectNode exchange = (ObjectNode) scenario.requiredAt("/exchanges/0");
            ObjectNode body =
                    (ObjectNode)
                            ContentfulClient.JSON.readTree(exchange.required("body").textValue());
            body.put("dimension", decimal);
            exchange.put("body", ContentfulClient.JSON.writeValueAsString(body));
            ((ObjectNode) scenario.requiredAt("/expected/output/data")).put("dimension", decimal);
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
        Scope scope = new Scope("contentful-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("delivery_token", "test-token");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("contentful", "contentful"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "contentful",
                        "contentful",
                        "github.com/superdurable/dex-connectors-library/connectors/contentful/go",
                        "contentful",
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
