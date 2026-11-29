// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shoplazza;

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
class ShoplazzaFlowTest {

    @TempDir Path directory;

    @Test
    void retriesGetShop() throws Exception {
        try (Fixture api = new Fixture()) {
            GetShopOutput value =
                    read(
                            new GetShopFlow(api.client.getShop()),
                            ShoplazzaClient.JSON.treeToValue(
                                    api.scenario.required("input"), GetShopInput.class),
                            GetShopOutput.class);
            assertEquals(
                    api.scenario.requiredAt("/expected/output"),
                    ShoplazzaClient.JSON.valueToTree(value));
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
                new Thread(serving, "shoplazza-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(10));
                String flowId = "shoplazza-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(10));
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
        final ShoplazzaClient client;

        final JsonNode scenario;

        Fixture() throws Exception {
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/shoplazza/scenarios.json");
            JsonNode recorded =
                    ShoplazzaClient.JSON.readTree(Paths.get(path).toFile()).path("scenarios");
            scenario =
                    java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
                            .filter(s -> s.path("name").asText().equals("getShop-int64"))
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            ProviderHttpClient loopback =
                    new ProviderHttpClient(
                            Duration.ofSeconds(10), AddressPolicy.PRIVATE_NETWORK_HTTP);
            client =
                    ShoplazzaClient.fromProject(
                            exampleProject("sample.myshoplaza.com"),
                            "shoplazza",
                            request -> {
                                java.net.URI endpoint = java.net.URI.create(request.getUrl());
                                assertEquals(
                                        "https://sample.myshoplaza.com/openapi/2027-01/shop?fields=id&fields=name&fields=domain&fields=currency",
                                        request.getUrl());
                                ProviderHttpRequest.Builder local =
                                        ProviderHttpRequest.newBuilder(
                                                request.getMethod(),
                                                origin
                                                        + endpoint.getRawPath()
                                                        + "?"
                                                        + endpoint.getRawQuery());
                                request.getHeaders().forEach(local::header);
                                return loopback.send(local.body(request.getBody()).build());
                            });
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                JsonNode recorded = scenario.path("exchanges").get(0);
                assertEquals("GET", exchange.getRequestMethod());
                assertEquals("/openapi/2027-01/shop", exchange.getRequestURI().getRawPath());
                assertEquals(
                        "fields=id&fields=name&fields=domain&fields=currency",
                        exchange.getRequestURI().getRawQuery());
                assertEquals("application/json", exchange.getRequestHeaders().getFirst("Accept"));
                assertEquals(
                        "test-shoplazza-token",
                        exchange.getRequestHeaders().getFirst("Access-Token"));
                assertEquals(-1, exchange.getRequestBody().read());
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

    static LoadedProject exampleProject(String shopDomain) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("shoplazza-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode().put("access_token", "test-shoplazza-token");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("shoplazza", "shoplazza"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "shoplazza",
                        "shoplazza",
                        "github.com/superdurable/dex-connectors-library/connectors/shoplazza/go",
                        "shoplazza",
                        json.createObjectNode()
                                .put("shopDomain", shopDomain)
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
