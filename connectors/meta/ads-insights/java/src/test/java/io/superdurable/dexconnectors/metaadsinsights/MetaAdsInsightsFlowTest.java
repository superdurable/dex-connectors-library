// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.metaadsinsights;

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
class MetaAdsInsightsFlowTest {

    @TempDir Path directory;

    @Test
    void retriesGetAd() throws Exception {
        verifyExample("getAd-success", client -> new GetAdFlow(client.getAd()),
                GetAdFlow.Request.class, AdMetadata.class);
    }

    @Test
    void retriesListAds() throws Exception {
        verifyExample("listAds-listed", client -> new ListAdsFlow(client.listAds()),
                ListAdsFlow.Request.class, MarketingObjectsPage.class);
    }

    @Test
    void retriesListAdSets() throws Exception {
        verifyExample("listAdSets-listed", client -> new ListAdSetsFlow(client.listAdSets()),
                ListAdSetsFlow.Request.class, MarketingObjectsPage.class);
    }

    @Test
    void retriesListCampaigns() throws Exception {
        verifyExample("listCampaigns-listed", client -> new ListCampaignsFlow(client.listCampaigns()),
                ListCampaignsFlow.Request.class, MarketingObjectsPage.class);
    }

    @Test
    void retriesGetInsights() throws Exception {
        verifyExample("getInsights-listed", client -> new GetInsightsFlow(client.getInsights()),
                GetInsightsFlow.Request.class, InsightsPage.class);
    }

    private <I, O> void verifyExample(
            String scenarioName,
            Function<MetaAdsInsightsClient, Flow<I>> flow,
            Class<I> input,
            Class<O> output)
            throws Exception {
        try (Fixture api = new Fixture(scenarioName)) {
            O result =
                    read(
                            flow.apply(api.client),
                            MetaAdsInsightsClient.JSON.treeToValue(
                                    api.scenario.required("input"), input),
                            output);
            JsonNode expected = api.scenario.path("expected").path("output");
            JsonNode actual =
                    MetaAdsInsightsClient.JSON.readTree(MetaAdsInsightsClient.JSON.writeValueAsBytes(result));
            assertTrue(
                    expected.equals(MetaAdsInsightsFlowTest::compareJsonValues, actual),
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
                new Thread(serving, "meta-ads-insights-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(15));
                String flowId = "meta-ads-insights-" + UUID.randomUUID();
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
        final MetaAdsInsightsClient client;

        final JsonNode scenario;

        Fixture(String scenarioName) throws Exception {
            String path = System.getenv().getOrDefault("CONNECTOR_CONFORMANCE_FIXTURE",
                    "../../../../conformance/connectors/meta/ads-insights/scenarios.json");
            JsonNode recorded = MetaAdsInsightsClient.JSON.readTree(Paths.get(path).toFile()).required("scenarios");
            scenario =
                    java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
                            .filter(s -> s.path("name").asText().equals(scenarioName))
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            client = MetaAdsInsightsClient.fromProject(exampleProject(origin), "meta-ads-insights");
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
                assertEquals("application/json", exchange.getRequestHeaders().getFirst("Accept"));
                assertEquals("Dex Connector (https://superdurable.io)",
                        exchange.getRequestHeaders().getFirst("User-Agent"));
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
        Scope scope = new Scope("meta-ads-insights-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("user_access_token", "test-marketing-token");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("meta-ads-insights", "meta-ads-insights"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "meta-ads-insights",
                        "meta-ads-insights",
                        "github.com/superdurable/dex-connectors-library/connectors/meta/ads-insights/go",
                        "meta-ads-insights",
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
