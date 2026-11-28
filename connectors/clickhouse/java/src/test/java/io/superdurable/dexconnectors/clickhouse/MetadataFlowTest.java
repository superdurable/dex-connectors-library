// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.clickhouse;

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
class MetadataFlowTest {

    @TempDir Path directory;

    @Test
    void retriesListDatabases() throws Exception {
        try (Fixture api = new Fixture("listDatabases")) {
            DatabasesPage page =
                    read(
                            new ListDatabasesFlow(api.client.listDatabases()),
                            new ListDatabasesFlow.DatabaseCatalogRequest(),
                            DatabasesPage.class);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    new ObjectMapper().valueToTree(page));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retriesListTables() throws Exception {
        try (Fixture api = new Fixture("listTables")) {
            TablesPage page =
                    read(
                            new ListTablesFlow(api.client.listTables()),
                            new ListTablesFlow.TableCatalogRequest("analytics"),
                            TablesPage.class);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    new ObjectMapper().valueToTree(page));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retriesListColumns() throws Exception {
        try (Fixture api = new Fixture("listColumns")) {
            ColumnsPage page =
                    read(
                            new ListColumnsFlow(api.client.listColumns()),
                            new ListColumnsFlow.TableSchemaRequest("analytics", "events"),
                            ColumnsPage.class);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    new ObjectMapper().valueToTree(page));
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
                new Thread(serving, "clickhouse-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "clickhouse-" + UUID.randomUUID();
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
        final ClickHouseClient client;

        final JsonNode scenario;

        Fixture(String operation) throws Exception {
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/clickhouse/scenarios.json");
            JsonNode recorded =
                    new ObjectMapper().readTree(Paths.get(path).toFile()).path("scenarios");
            scenario =
                    java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
                            .filter(s -> s.path("name").asText().equals(operation + "-listed"))
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            client = ClickHouseClient.fromProject(exampleProject(origin), "clickhouse");
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                assertEquals("reader", exchange.getRequestHeaders().getFirst("X-Clickhouse-User"));
                assertEquals(
                        "sample-clickhouse-password",
                        exchange.getRequestHeaders().getFirst("X-Clickhouse-Key"));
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

    static LoadedProject exampleProject(String origin) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("clickhouse-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("username", "reader")
                        .put("password", "sample-clickhouse-password");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("clickhouse", "clickhouse"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "clickhouse",
                        "clickhouse",
                        "github.com/superdurable/dex-connectors-library/connectors/clickhouse/go",
                        "clickhouse",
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
