// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.facebookleadads;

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
class FacebookLeadAdsFlowTest {

    @TempDir Path directory;

    @Test
    void retriesGetLead() throws Exception {
        verifyExample(
                "getLead",
                client -> new GetLeadFlow(client.getLead()),
                GetLeadInput.class,
                LeadMetadata.class);
    }

    @Test
    void retriesListLeadForms() throws Exception {
        verifyExample(
                "listLeadForms",
                client -> new ListLeadFormsFlow(client.listLeadForms()),
                ListLeadFormsInput.class,
                LeadFormsPage.class);
    }

    @Test
    void retriesListLeads() throws Exception {
        verifyExample(
                "listLeads",
                client -> new ListLeadsFlow(client.listLeads()),
                ListLeadsInput.class,
                LeadsPage.class);
    }

    private <I, O> void verifyExample(
            String operation,
            Function<FacebookLeadAdsClient, Flow<I>> flow,
            Class<I> input,
            Class<O> output)
            throws Exception {
        try (Fixture api = new Fixture(operation)) {
            O result =
                    read(
                            flow.apply(api.client),
                            FacebookLeadAdsClient.JSON.treeToValue(
                                    api.scenario.required("input"), input),
                            output);
            JsonNode expected = api.scenario.path("expected").path("output");
            JsonNode actual =
                    FacebookLeadAdsClient.JSON.readTree(
                            FacebookLeadAdsClient.JSON.writeValueAsBytes(result));
            assertTrue(
                    expected.equals(FacebookLeadAdsFlowTest::compareJsonValues, actual),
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
                new Thread(serving, "facebook-lead-ads-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(15));
                String flowId = "facebook-lead-ads-" + UUID.randomUUID();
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
        final FacebookLeadAdsClient client;

        final JsonNode scenario;

        Fixture(String operation) throws Exception {
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../../conformance/connectors/meta/facebook-lead-ads/scenarios.json");
            JsonNode recorded =
                    FacebookLeadAdsClient.JSON.readTree(Paths.get(path).toFile()).path("scenarios");
            String scenarioName;
            switch (operation) {
                case "getLead":
                    scenarioName = "getLead-mixed-provider-keys";
                    break;
                case "listLeadForms":
                    scenarioName = "listLeadForms-cursor-encoding";
                    break;
                case "listLeads":
                    scenarioName = "listLeads-metadataOnly";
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
            client =
                    FacebookLeadAdsClient.fromProject(
                            exampleProject(origin + "/v25.0"), "facebook-lead-ads");
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                JsonNode recorded = scenario.path("exchanges").get(0);
                assertEquals("GET", exchange.getRequestMethod());
                assertEquals("application/json", exchange.getRequestHeaders().getFirst("Accept"));
                assertEquals(
                        "/v25.0" + recorded.path("path").asText(),
                        exchange.getRequestURI().getRawPath());
                assertEquals(
                        recorded.path("requestHeaders").path("Authorization").get(0).asText(),
                        exchange.getRequestHeaders().getFirst("Authorization"));
                assertEquals(
                        "Dex Connector (https://superdurable.io)",
                        exchange.getRequestHeaders().getFirst("User-Agent"));
                assertNull(exchange.getRequestHeaders().getFirst("Idempotency-Key"));
                assertEquals(-1, exchange.getRequestBody().read());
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
        Scope scope = new Scope("facebook-lead-ads-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode().put("page_access_token", "test-page-token");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("facebook-lead-ads", "facebook-lead-ads"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "facebook-lead-ads",
                        "facebook-lead-ads",
                        "github.com/superdurable/dex-connectors-library/connectors/meta/facebook-lead-ads/go",
                        "facebook-lead-ads",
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
