// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.volcengine;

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
class DescribeRegionsFlowTest {

    @TempDir Path directory;

    @org.junit.jupiter.params.ParameterizedTest
    @org.junit.jupiter.params.provider.ValueSource(booleans = {false, true})
    void retriesDescribeRegions(boolean useWorkerEnvironment) throws Exception {
        try (Fixture api = new Fixture("describeRegions", useWorkerEnvironment)) {
            DescribeRegionsOutput page =
                    read(
                            new DescribeRegionsFlow(api.client.describeRegions()),
                            new ObjectMapper()
                                    .treeToValue(
                                            api.scenario.path("input"),
                                            DescribeRegionsFlow.RegionSelection.class),
                            DescribeRegionsOutput.class);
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
                new Thread(serving, "volcengine-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "volcengine-" + UUID.randomUUID();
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
        final VolcengineClient client;

        final boolean usingEnvironment;
        final JsonNode scenario;

        Fixture(String operation, boolean useWorkerEnvironment) throws Exception {
            usingEnvironment = useWorkerEnvironment;
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/volcengine/scenarios.json");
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
            if (useWorkerEnvironment) {
                Map<String, String> environment = new HashMap<>();
                environment.put("VOLCENGINE_BASE_URL", origin);
                environment.put("VOLCENGINE_ACCESS_KEY_ID", "AKLTtest-access-key");
                environment.put("VOLCENGINE_SECRET_ACCESS_KEY", "test-secret-access-key");
                client = VolcengineWorker.clientFromEnvironment(environment);
            } else {
                client = VolcengineClient.fromProject(exampleProject(origin), "volcengine");
            }
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                JsonNode recorded = scenario.path("exchanges").get(0);
                assertEquals("GET", exchange.getRequestMethod());
                assertEquals(
                        "/?Action=DescribeRegions&MaxResults=20&NextToken=next-page%3D&Version=2020-04-01",
                        exchange.getRequestURI().toString());
                assertEquals(-1, exchange.getRequestBody().read());
                com.sun.net.httpserver.Headers headers = exchange.getRequestHeaders();
                assertEquals("application/json", headers.getFirst("Accept"));
                assertNull(headers.getFirst("Idempotency-Key"));
                String date = headers.getFirst("X-Date"),
                        region = headers.getFirst("Region"),
                        service = headers.getFirst("Service");
                assertEquals(usingEnvironment ? "cn-beijing" : "cn-shanghai", region);
                assertEquals(usingEnvironment ? "ecs" : "ecs_test", service);
                long seconds =
                        java.time.LocalDateTime.parse(
                                        date,
                                        java.time.format.DateTimeFormatter.ofPattern(
                                                "yyyyMMdd'T'HHmmss'Z'"))
                                .toEpochSecond(java.time.ZoneOffset.UTC);
                String hashEmpty =
                        hex(java.security.MessageDigest.getInstance("SHA-256").digest(new byte[0]));
                String canonical =
                        "GET\n/\n"
                                + exchange.getRequestURI().getRawQuery()
                                + "\nhost:"
                                + headers.getFirst("Host")
                                + "\nx-date:"
                                + date
                                + "\n\nhost;x-date\n"
                                + hashEmpty;
                String hash =
                        hex(
                                java.security.MessageDigest.getInstance("SHA-256")
                                        .digest(utf8(canonical)));
                String scope = date.substring(0, 8) + "/" + region + "/" + service + "/request";
                byte[] key = utf8("test-secret-access-key");
                for (String part : scope.split("/")) key = hmac(key, part);
                String signature =
                        hex(hmac(key, "HMAC-SHA256\n" + date + "\n" + scope + "\n" + hash));
                assertEquals(
                        "HMAC-SHA256 Credential=AKLTtest-access-key/"
                                + scope
                                + ", SignedHeaders=host;x-date, Signature="
                                + signature,
                        headers.getFirst("Authorization"));
                assertTrue(Math.abs(java.time.Instant.now().getEpochSecond() - seconds) < 60);
                int status = sent.incrementAndGet() == 1 ? 503 : 200;
                String body = scenario.path("exchanges").get(0).path("body").asText();
                byte[] bytes = body.getBytes(java.nio.charset.StandardCharsets.UTF_8);
                exchange.sendResponseHeaders(status, bytes.length);
                exchange.getResponseBody().write(bytes);
            } catch (java.security.GeneralSecurityException impossible) {
                throw new AssertionError(impossible);
            } finally {
                exchange.close();
            }
        }

        static byte[] utf8(String text) {
            return text.getBytes(java.nio.charset.StandardCharsets.UTF_8);
        }

        static String hex(byte[] bytes) {
            return String.format("%064x", new java.math.BigInteger(1, bytes));
        }

        static byte[] hmac(byte[] key, String message)
                throws java.security.GeneralSecurityException {
            javax.crypto.Mac mac = javax.crypto.Mac.getInstance("HmacSHA256");
            mac.init(new javax.crypto.spec.SecretKeySpec(key, "HmacSHA256"));
            return mac.doFinal(utf8(message));
        }

        public void close() {
            server.stop(0);
        }
    }

    static LoadedProject exampleProject(String origin) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("volcengine-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("access_key_id", "AKLTtest-access-key")
                        .put("secret_access_key", "test-secret-access-key");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("volcengine", "volcengine"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "volcengine",
                        "volcengine",
                        "github.com/superdurable/dex-connectors-library/connectors/volcengine/go",
                        "volcengine",
                        json.createObjectNode()
                                .put("baseUrl", origin)
                                .put("region", "cn-shanghai")
                                .put("service", "ecs_test")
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
