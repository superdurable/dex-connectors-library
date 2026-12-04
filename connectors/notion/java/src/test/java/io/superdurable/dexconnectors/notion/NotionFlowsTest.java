// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import io.superdurable.dex.BlobCache;
import io.superdurable.dex.BlobCacheConfig;
import io.superdurable.dex.Client;
import io.superdurable.dex.ClientOptions;
import io.superdurable.dex.Flow;
import io.superdurable.dex.FlowResult;
import io.superdurable.dex.FlowStatus;
import io.superdurable.dex.Registry;
import io.superdurable.dex.Worker;
import io.superdurable.dex.WorkerOptions;
import io.superdurable.dexconnectors.sdk.projectconfig.Configuration;
import io.superdurable.dexconnectors.sdk.projectconfig.ConfigurationStore;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionConfiguration;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionKey;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionStore;
import io.superdurable.dexconnectors.sdk.projectconfig.CredentialMaterial;
import io.superdurable.dexconnectors.sdk.projectconfig.InMemoryObjectStore;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.projectconfig.ProjectConfigurationLoader;
import io.superdurable.dexconnectors.sdk.projectconfig.Scope;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.Duration;
import java.util.Collections;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;
import java.util.stream.StreamSupport;
import java.util.function.Function;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

@Tag("dex-dev")
final class NotionFlowsTest {
    @Test
    void retriesSearchAfterProvider503(@TempDir Path cacheDirectory) throws Exception {
        run(cacheDirectory, "searched", provider -> new SearchFlow(provider.search()), SearchFlow.Request.class, SearchOutput.class);
    }

    @Test
    void retriesThePageReadWhenLoadingBlocksReturns503(@TempDir Path cacheDirectory) throws Exception {
        run(cacheDirectory, "getPage-content", provider -> new GetPageFlow(provider.getPage()),
                GetPageFlow.Request.class, GetPageOutput.class);
    }

    @Test
    void retriesDatabaseLookupAndQueryAfter503(@TempDir Path cacheDirectory) throws Exception {
        run(cacheDirectory, "queryDatabase-database-lookup", provider -> new QueryDatabaseFlow(provider.queryDatabase()),
                QueryDatabaseFlow.Request.class, QueryDatabaseOutput.class);
    }

    @Test
    void resendsTheSameAbsolutePatchAfter503(@TempDir Path cacheDirectory) throws Exception {
        run(cacheDirectory, "updated", provider -> new UpdatePagePropertiesFlow(provider.updatePageProperties()),
                UpdatePagePropertiesFlow.Request.class, UpdatePagePropertiesOutput.class);
    }

    @Test
    void retriesOnlyReadBackAfterNotionReturnsTheSavedPageId(@TempDir Path cacheDirectory) throws Exception {
        run(cacheDirectory, "createPage-committed", provider -> new CreatePageFlow(provider.createPage()),
                CreatePageFlow.Request.class, CreatePageOutput.class);
    }

    private static <I, O> void run(Path cacheDirectory, String scenarioName, Function<NotionClient, Flow<I>> makeFlow,
            Class<I> inputType, Class<O> outputType) throws Exception {
        String fixture = System.getenv().getOrDefault("CONNECTOR_CONFORMANCE_FIXTURE", ConnectorConformanceTest.FIXTURE);
        JsonNode scenarios = NotionClient.JSON.readTree(Paths.get(fixture).toFile()).required("scenarios");
        JsonNode scenario = StreamSupport.stream(scenarios.spliterator(), false)
                .filter(row -> scenarioName.equals(row.path("name").asText())).findFirst().get();
        JsonNode recorded = scenario.required("exchanges");
        boolean resumeSavedPage = inputType == CreatePageFlow.Request.class;
        AtomicInteger sent = new AtomicInteger();
        AtomicReference<Throwable> requestFailure = new AtomicReference<>();
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext("/", exchange -> answer(exchange, recorded, resumeSavedPage, sent, requestFailure));
        server.start();
        try {
            String endpoint = "http://127.0.0.1:" + server.getAddress().getPort();
            NotionClient provider = NotionClient.fromProject(project(endpoint), NotionExampleOperations.CONNECTION_NAME);
            Flow<I> flow = makeFlow.apply(provider);
            Registry registry = new Registry(Collections.singletonList(flow));
            String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
            FutureTask<Void> workerTask;
            try (BlobCache cache = BlobCache.open(new BlobCacheConfig(cacheDirectory.toString(), 16L << 20));
                    Client client = new Client(registry, cache, new ClientOptions(address));
                    Worker worker = new Worker(registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
                workerTask = new FutureTask<>(() -> { worker.start(); return null; });
                new Thread(workerTask, "notion-example-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(20));
                String id = flow.getFlowType() + "-" + UUID.randomUUID();
                JsonNode input = scenario.required("input");
                if (inputType == UpdatePagePropertiesFlow.Request.class || resumeSavedPage) {
                    Map.Entry<String, JsonNode> title = input.required("properties").fields().next();
                    ObjectNode request = ((ObjectNode) input).deepCopy();
                    request.remove("properties");
                    input = request.put("titleProperty", title.getKey()).put("title", title.getValue().required("text").asText());
                }
                client.startFlow(flow, id, NotionClient.JSON.treeToValue(input, inputType));
                FlowResult result = client.waitForFlow(id, Duration.ofSeconds(15));
                assertNull(requestFailure.get(), () -> String.valueOf(requestFailure.get()));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                JsonNode value = NotionClient.JSON.valueToTree(result.getSingleOutput(outputType));
                ObjectNode expected = scenario.at("/expected/output").deepCopy();
                if (resumeSavedPage) assertTrue(expected.remove("confirmedAfterTimeout").asBoolean());
                assertEquals(expected, value);
                assertEquals(resumeSavedPage ? 3 : recorded.size() * 2, sent.get());
            }
            workerTask.get(20, TimeUnit.SECONDS);
        } finally {
            server.stop(0);
        }
    }

    private static void answer(HttpExchange exchange, JsonNode exchanges, boolean resumeSavedPage,
            AtomicInteger sent, AtomicReference<Throwable> requestFailure) throws IOException {
        try {
            int index = sent.getAndIncrement();
            int count = exchanges.size();
            assertTrue(index < (resumeSavedPage ? 3 : count * 2), "extra Notion request");
            JsonNode recorded = exchanges.get(resumeSavedPage ? Math.min(index, 1) : index % count);
            assertEquals(recorded.required("method").asText(), exchange.getRequestMethod());
            assertEquals("/v1" + recorded.required("path").asText(), exchange.getRequestURI().getPath());
            assertEquals("2026-03-11", exchange.getRequestHeaders().getFirst("Notion-Version"));
            assertNull(exchange.getRequestHeaders().getFirst("Idempotency-Key"));
            assertEquals("Bearer ntn_test_token_value", exchange.getRequestHeaders().getFirst("Authorization"));
            if (recorded.has("requestBody"))
                assertEquals(recorded.get("requestBody"), NotionClient.JSON.readTree(exchange.getRequestBody()));
            else assertEquals(-1, exchange.getRequestBody().read());
            Map<String, List<String>> parameters = new LinkedHashMap<>();
            recorded.path("query").fields().forEachRemaining(entry -> {
                List<String> values = new ArrayList<>();
                entry.getValue().forEach(value -> values.add(value.asText()));
                parameters.put(entry.getKey(), values);
            });
            assertEquals(ProviderHttp.encodeQueryValues(parameters), NotionRecords.empty(exchange.getRequestURI().getRawQuery()));
            if (index == (resumeSavedPage ? 1 : count - 1)) {
                exchange.sendResponseHeaders(503, -1);
                return;
            }
            byte[] body = recorded.required("body").asText().getBytes(StandardCharsets.UTF_8);
            exchange.sendResponseHeaders(recorded.required("status").asInt(), body.length);
            exchange.getResponseBody().write(body);
        } catch (AssertionError failure) {
            requestFailure.compareAndSet(null, failure);
            exchange.sendResponseHeaders(400, -1);
        } finally {
            exchange.close();
        }
    }

    private static LoadedProject project(String endpoint) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("notion-example", "preview");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(new ConnectionKey("notion", NotionExampleOperations.CONNECTION_NAME), 0,
                new CredentialMaterial(NotionClient.JSON.createObjectNode().put("api_token", "ntn_test_token_value"),
                        null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry = new ConnectionConfiguration("notion", NotionExampleOperations.CONNECTION_NAME,
                "github.com/superdurable/dex-connectors-library/connectors/notion/go", "notion",
                NotionClient.JSON.createObjectNode().put("endpoint", endpoint));
        Configuration written = configs.writeConfiguration(0, Configuration.newBuilder(scope, 1)
                .addConnection(entry).build()).getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
