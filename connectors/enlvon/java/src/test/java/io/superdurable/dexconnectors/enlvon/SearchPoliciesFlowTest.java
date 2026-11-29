// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.enlvon;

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
class SearchPoliciesFlowTest {

    @TempDir Path directory;

    @Test
    void retriesSearchPolicies() throws Exception {
        try (Fixture api = new Fixture("searchPolicies")) {
            SearchPoliciesOutput page =
                    read(
                            new SearchPoliciesFlow(api.client.searchPolicies()),
                            EnlvonClient.JSON.treeToValue(
                                    api.scenario.required("input"), SearchPoliciesInput.class),
                            SearchPoliciesOutput.class);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    new ObjectMapper().readTree(new ObjectMapper().writeValueAsBytes(page)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void rejectsUnofficialOriginsBeforeResolvingCredentials() throws Exception {
        for (String origin :
                Arrays.asList(
                        "http://enlvon.com",
                        "https://enlvon.com:8443",
                        "https://other.example",
                        "https://enlvon.com/custom")) {
            LoadedProject project = exampleProject(origin);
            assertThrows(
                    IllegalArgumentException.class,
                    () -> EnlvonClient.fromProject(project, "enlvon"));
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
                new Thread(serving, "enlvon-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "enlvon-" + UUID.randomUUID();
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
        final EnlvonClient client;

        final JsonNode scenario;

        Fixture(String operation) throws Exception {
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/enlvon/scenarios.json");
            JsonNode recorded =
                    new ObjectMapper().readTree(Paths.get(path).toFile()).path("scenarios");
            scenario =
                    java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
                            .filter(s -> s.path("name").asText().equals(operation + "-success"))
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            ProviderHttpClient local =
                    new ProviderHttpClient(
                            Duration.ofSeconds(10), AddressPolicy.PRIVATE_NETWORK_HTTP);
            client =
                    EnlvonClient.fromProject(
                            exampleProject("https://enlvon.com"),
                            "enlvon",
                            request -> {
                                assertEquals(
                                        "https://enlvon.com/api/search?q=%E5%88%86%E6%97%B6%E7%94%B5%E4%BB%B7&top_k=1",
                                        request.getUrl());
                                ProviderHttpRequest.Builder redirected =
                                        ProviderHttpRequest.newBuilder(
                                                request.getMethod(),
                                                origin
                                                        + "/api/search?q=%E5%88%86%E6%97%B6%E7%94%B5%E4%BB%B7&top_k=1");
                                request.getHeaders().forEach(redirected::header);
                                return local.send(redirected.body(request.getBody()).build());
                            });
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                JsonNode recorded = scenario.path("exchanges").get(0);
                assertEquals("GET", exchange.getRequestMethod());
                assertEquals(
                        "/api/search?q=%E5%88%86%E6%97%B6%E7%94%B5%E4%BB%B7&top_k=1",
                        exchange.getRequestURI().toString());
                assertEquals("enl_test-secret", exchange.getRequestHeaders().getFirst("X-API-Key"));
                assertEquals("application/json", exchange.getRequestHeaders().getFirst("Accept"));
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
        Scope scope = new Scope("enlvon-search", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("api_key", "enl_test-secret");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("enlvon", "enlvon"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "enlvon",
                        "enlvon",
                        "github.com/superdurable/dex-connectors-library/connectors/enlvon/go",
                        "enlvon",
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
