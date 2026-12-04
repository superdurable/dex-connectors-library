// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wangdian;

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
class ListShopsFlowTest {

    @TempDir Path directory;

    @org.junit.jupiter.params.ParameterizedTest
    @org.junit.jupiter.params.provider.ValueSource(booleans = {false, true})
    void retriesListShops(boolean useWorkerEnvironment) throws Exception {
        try (Fixture api = new Fixture("listShops", useWorkerEnvironment)) {
            ListShopsOutput page =
                    read(
                            new ListShopsFlow(api.client.listShops()),
                            new ListShopsFlow.ListShopsRequest(
                                    api.scenario.path("input").path("page").longValue(),
                                    api.scenario.path("input").path("pageSize").longValue()),
                            ListShopsOutput.class);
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
                new Thread(serving, "wangdian-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "wangdian-" + UUID.randomUUID();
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
        final WangdianClient client;

        final JsonNode scenario;

        Fixture(String operation, boolean useWorkerEnvironment) throws Exception {
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/wangdian/scenarios.json");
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
            ProviderHttpTransport transport =
                    request -> {
                        assertEquals(
                                "https://openapi.huice.com/openapi/shop.php", request.getUrl());
                        ProviderHttpRequest.Builder redirected =
                                ProviderHttpRequest.newBuilder(
                                        request.getMethod(), origin + "/openapi/shop.php");
                        request.getHeaders().forEach(redirected::header);
                        return new ProviderHttpClient(
                                        Duration.ofSeconds(10), AddressPolicy.PRIVATE_NETWORK_HTTP)
                                .send(redirected.body(request.getBody()).build());
                    };
            if (useWorkerEnvironment) {
                Map<String, String> environment = new HashMap<>();
                environment.put("WANGDIAN_SID", "test2");
                environment.put("WANGDIAN_APP_KEY", "test2-xx");
                environment.put("WANGDIAN_APP_SECRET", "12345");
                client =
                        new WangdianClient(
                                WangdianWorker.credentialsFromEnvironment(environment),
                                transport,
                                2097152);
            } else {
                client =
                        WangdianClient.fromProject(
                                exampleProject("https://openapi.huice.com"), "wangdian", transport);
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
                        "application/x-www-form-urlencoded",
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
                StringJoiner parts = new StringJoiner(";");
                new TreeMap<>(form)
                        .forEach((key, values) -> {
                            if (!"sign".equals(key)) {
                                String value = values.get(0);
                                parts.add(
                                        String.format(
                                                Locale.ROOT,
                                                "%02d-%s:%04d-%s",
                                                key.length(),
                                                key,
                                                value.length(),
                                                value));
                            }
                        });
                String signed = parts.toString() + "12345";
                try {
                    byte[] digest =
                            java.security.MessageDigest.getInstance("MD5")
                                    .digest(
                                            signed.toString()
                                                    .getBytes(
                                                            java.nio.charset.StandardCharsets
                                                                    .UTF_8));
                    assertEquals(
                            String.format(
                                    Locale.ROOT, "%032x", new java.math.BigInteger(1, digest)),
                            form.get("sign").get(0));
                } catch (java.security.NoSuchAlgorithmException unavailable) {
                    throw new AssertionError(unavailable);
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

    static LoadedProject exampleProject(String baseUrl) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("wangdian-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("sid", "test2")
                        .put("app_key", "test2-xx")
                        .put("app_secret", "12345");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("wangdian", "wangdian"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ObjectNode settings = json.createObjectNode().put("timeout", 0).put("maxResponseBytes", 0);
        if (baseUrl != null) settings.put("baseUrl", baseUrl);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "wangdian",
                        "wangdian",
                        "github.com/superdurable/dex-connectors-library/connectors/wangdian/go",
                        "wangdian",
                        settings);
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
