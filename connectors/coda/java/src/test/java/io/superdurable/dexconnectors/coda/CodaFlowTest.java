// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.coda;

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
class CodaFlowTest {

    @TempDir Path directory;

    @Test
    void retriesListDocs() throws Exception {
        verifyExample(
                "listDocs",
                client -> new ListDocsFlow(client.listDocs()),
                ListDocsInput.class,
                DocsPage.class);
    }

    @Test
    void retriesGetDoc() throws Exception {
        verifyExample(
                "getDoc", client -> new GetDocFlow(client.getDoc()), GetDocInput.class, Doc.class);
    }

    @Test
    void retriesListTables() throws Exception {
        verifyExample(
                "listTables",
                client -> new ListTablesFlow(client.listTables()),
                ListTablesInput.class,
                TablesPage.class);
    }

    @Test
    void retriesGetTable() throws Exception {
        verifyExample(
                "getTable",
                client -> new GetTableFlow(client.getTable()),
                GetTableInput.class,
                Table.class);
    }

    @Test
    void retriesListColumns() throws Exception {
        verifyExample(
                "listColumns",
                client -> new ListColumnsFlow(client.listColumns()),
                ListColumnsInput.class,
                ColumnsPage.class);
    }

    @Test
    void retriesListRows() throws Exception {
        verifyExample(
                "listRows",
                client -> new ListRowsFlow(client.listRows()),
                ListRowsInput.class,
                ListRowsOutput.class);
    }

    @Test
    void retriesGetRow() throws Exception {
        verifyExample(
                "getRow",
                client -> new GetRowFlow(client.getRow()),
                GetRowInput.class,
                GetRowOutput.class);
    }

    private <I, O> void verifyExample(
            String operation, Function<CodaClient, Flow<I>> flow, Class<I> input, Class<O> output)
            throws Exception {
        try (Fixture api = new Fixture(operation)) {
            O result =
                    read(
                            flow.apply(api.client),
                            CodaClient.JSON.treeToValue(api.scenario.required("input"), input),
                            output);
            JsonNode expected = api.scenario.path("expected").path("output");
            JsonNode actual = CodaClient.JSON.readTree(CodaClient.JSON.writeValueAsBytes(result));
            assertTrue(
                    expected.equals(CodaFlowTest::compareJsonValues, actual),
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
                new Thread(serving, "coda-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(15));
                String flowId = "coda-" + UUID.randomUUID();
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
        final CodaClient client;

        final JsonNode scenario;

        Fixture(String operation) throws Exception {
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/coda/scenarios.json");
            JsonNode recorded =
                    CodaClient.JSON.readTree(Paths.get(path).toFile()).path("scenarios");
            String scenarioName;
            switch (operation) {
                case "listRows":
                case "getRow":
                    scenarioName = operation + "-large-integer";
                    break;
                case "listDocs":
                    scenarioName = "listDocs-opaqueToken";
                    break;
                default:
                    scenarioName = operation + "-success";
            }
            scenario =
                    java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
                            .filter(s -> s.path("name").asText().equals(scenarioName))
                            .findFirst()
                            .get();
            if (operation.equals("getRow") || operation.equals("listRows"))
                addPreciseCell(scenario, operation);
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            client = CodaClient.fromProject(exampleProject(origin + "/apis/v1"), "coda");
            server.createContext("/", this::answer);
            server.start();
        }

        // Check decimal cells on the persisted result as well as the provider response.
        private static void addPreciseCell(JsonNode scenario, String operation) throws IOException {
            java.math.BigDecimal decimal =
                    new java.math.BigDecimal("0.12345678901234567890123456789");
            ObjectNode exchange = (ObjectNode) scenario.requiredAt("/exchanges/0");
            JsonNode body = CodaClient.JSON.readTree(exchange.required("body").textValue());
            String valuesPath = operation.equals("listRows") ? "/items/0/values" : "/values";
            ((ObjectNode) body.requiredAt(valuesPath)).put("c-Decimal", decimal);
            exchange.put("body", CodaClient.JSON.writeValueAsString(body));
            ((ObjectNode) scenario.requiredAt("/expected/output/data" + valuesPath))
                    .put("c-Decimal", decimal);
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
        Scope scope = new Scope("coda-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("api_token", "test-token");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("coda", "coda"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "coda",
                        "coda",
                        "github.com/superdurable/dex-connectors-library/connectors/coda/go",
                        "coda",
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
