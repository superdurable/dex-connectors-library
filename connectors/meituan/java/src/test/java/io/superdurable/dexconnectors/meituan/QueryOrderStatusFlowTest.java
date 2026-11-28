// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.meituan;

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
class QueryOrderStatusFlowTest {

    @TempDir Path directory;

    @org.junit.jupiter.params.ParameterizedTest
    @org.junit.jupiter.params.provider.ValueSource(booleans = {false, true})
    void retriesQueryOrderStatus(boolean useWorkerEnvironment) throws Exception {
        try (Fixture api = new Fixture("queryOrderStatus", useWorkerEnvironment)) {
            OrderStatusResult page =
                    read(
                            new QueryOrderStatusFlow(api.client.queryOrderStatus()),
                            new QueryOrderStatusFlow.QueryOrderStatusRequest(
                                    api.scenario.path("input").path("deliveryId").longValue(),
                                    api.scenario.path("input").path("meituanOrderId").asText()),
                            OrderStatusResult.class);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    new ObjectMapper().readTree(new ObjectMapper().writeValueAsBytes(page)));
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
                new Thread(serving, "meituan-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "meituan-" + UUID.randomUUID();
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
        final MeituanClient client;

        final JsonNode scenario;

        Fixture(String operation, boolean useWorkerEnvironment) throws Exception {
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/meituan/scenarios.json");
            JsonNode recorded =
                    new ObjectMapper().readTree(Paths.get(path).toFile()).path("scenarios");
            scenario =
                    java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
                            .filter(s -> s.path("name").asText().equals(operation + "-found"))
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            if (useWorkerEnvironment) {
                Map<String, String> environment = new HashMap<>();
                environment.put("MEITUAN_BASE_URL", origin);
                environment.put("MEITUAN_APP_KEY", "test-app-key");
                environment.put("MEITUAN_SECRET", "private-secret");
                client = MeituanWorker.clientFromEnvironment(environment);
            } else {
                client = MeituanClient.fromProject(exampleProject(origin), "meituan");
            }
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                JsonNode recorded = scenario.path("exchanges").get(0);
                assertEquals("POST", exchange.getRequestMethod());
                assertEquals(recorded.path("path").asText(), exchange.getRequestURI().toString());
                assertEquals(
                        "application/x-www-form-urlencoded; charset=UTF-8",
                        exchange.getRequestHeaders().getFirst("Content-Type"));
                java.io.ByteArrayOutputStream buffer = new java.io.ByteArrayOutputStream();
                byte[] chunk = new byte[1024];
                int count;
                while ((count = exchange.getRequestBody().read(chunk)) != -1)
                    buffer.write(chunk, 0, count);
                Map<String, List<String>> form =
                        ConnectorConformanceTest.decodeForm(buffer.toByteArray());
                JsonNode reference = recorded.get("form");
                String timestamp = form.get("timestamp").get(0);
                assertTrue(
                        Math.abs(
                                        java.time.Instant.now().getEpochSecond()
                                                - Long.parseLong(timestamp))
                                < 60);
                StringBuilder signed = new StringBuilder("private-secret");
                new TreeMap<>(form)
                        .forEach((name, values) -> {
                            if (!"sign".equals(name)) signed.append(name).append(values.get(0));
                        });
                try {
                    byte[] digest =
                            java.security.MessageDigest.getInstance("SHA-1")
                                    .digest(
                                            signed.toString()
                                                    .getBytes(
                                                            java.nio.charset.StandardCharsets
                                                                    .UTF_8));
                    assertEquals(
                            String.format("%040x", new java.math.BigInteger(1, digest)),
                            form.get("sign").get(0));
                } catch (java.security.NoSuchAlgorithmException impossible) {
                    throw new AssertionError(impossible);
                }
                for (String key : Arrays.asList("sign", "timestamp"))
                    form.put(key, Collections.singletonList(reference.get(key).get(0).asText()));
                assertEquals(reference, new ObjectMapper().valueToTree(form));
                int status = sent.incrementAndGet() == 1 ? 503 : 200;
                String body = scenario.path("exchanges").get(0).path("body").asText();
                byte[] bytes = body.getBytes(java.nio.charset.StandardCharsets.UTF_8);
                if (recorded.path("headers").has("Link"))
                    exchange.getResponseHeaders()
                            .add("Link", recorded.path("headers").get("Link").asText());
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
        Scope scope = new Scope("meituan-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("app_key", "test-app-key")
                        .put("secret", "private-secret");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("meituan", "meituan"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "meituan",
                        "meituan",
                        "github.com/superdurable/dex-connectors-library/connectors/meituan/go",
                        "meituan",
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
