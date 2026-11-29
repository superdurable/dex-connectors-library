// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.polyv;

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
class ListChannelsFlowTest {

    @TempDir Path directory;

    @Test
    void retriesListChannels() throws Exception {
        try (Fixture api = new Fixture("listChannels")) {
            ListChannelsOutput channels =
                    read(
                            new ListChannelsFlow(api.client.listChannels()),
                            PolyvClient.JSON.treeToValue(
                                    api.scenario.required("input"), ListChannelsInput.class),
                            ListChannelsOutput.class);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    new ObjectMapper().readTree(new ObjectMapper().writeValueAsBytes(channels)));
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
                new Thread(serving, "polyv-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "polyv-" + UUID.randomUUID();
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
        final PolyvClient client;

        final JsonNode scenario;

        Fixture(String operation) throws Exception {
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/polyv/scenarios.json");
            JsonNode recorded =
                    new ObjectMapper().readTree(Paths.get(path).toFile()).path("scenarios");
            scenario =
                    java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
                            .filter(s ->
                                    s.path("name")
                                            .asText()
                                            .equals(operation + "-exact-identifiers"))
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
                    PolyvClient.fromProject(
                            exampleProject(),
                            "polyv",
                            request -> {
                                java.net.URI url = java.net.URI.create(request.getUrl());
                                assertEquals("https", url.getScheme());
                                assertEquals("api.polyv.net", url.getHost());
                                assertEquals("/live/v3/user/channels", url.getRawPath());
                                ProviderHttpRequest.Builder redirected =
                                        ProviderHttpRequest.newBuilder(
                                                request.getMethod(),
                                                origin
                                                        + url.getRawPath()
                                                        + "?"
                                                        + url.getRawQuery());
                                request.getHeaders().forEach(redirected::header);
                                return local.send(redirected.body(request.getBody()).build());
                            });
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                assertEquals("GET", exchange.getRequestMethod());
                assertEquals("/live/v3/user/channels", exchange.getRequestURI().getPath());
                assertEquals("application/json", exchange.getRequestHeaders().getFirst("Accept"));
                String[] params = exchange.getRequestURI().getRawQuery().split("&");
                assertEquals(3, params.length);
                assertEquals("appId=testappid", params[0]);
                assertTrue(params[2].matches("timestamp=[0-9]+"));
                String material =
                        "test-polyv-secretappIdtestappidtimestamp"
                                + params[2].substring(10)
                                + "test-polyv-secret";
                try {
                    byte[] hash =
                            java.security.MessageDigest.getInstance("MD5")
                                    .digest(
                                            material.getBytes(
                                                    java.nio.charset.StandardCharsets.US_ASCII));
                    assertEquals(
                            "sign="
                                    + String.format(
                                            Locale.ROOT,
                                            "%032X",
                                            new java.math.BigInteger(1, hash)),
                            params[1]);
                } catch (java.security.NoSuchAlgorithmException missing) {
                    throw new AssertionError(missing);
                }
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

    static LoadedProject exampleProject() throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("polyv-channels", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("app_id", "testappid")
                        .put("app_secret", "test-polyv-secret");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("polyv", "polyv"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "polyv",
                        "polyv",
                        "github.com/superdurable/dex-connectors-library/connectors/polyv/go",
                        "polyv",
                        json.createObjectNode().put("timeout", 0).put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
