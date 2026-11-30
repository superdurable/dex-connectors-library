// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qiniu;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpServer;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;

@Tag("dex-dev")
class ListBucketsFlowTest {

    @TempDir Path directory;

    @Test
    void retriesAndReturnsListBuckets() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/qiniu/scenarios.json");
        JsonNode scenario =
                java.util.stream.StreamSupport.stream(
                                QiniuClient.JSON
                                        .readTree(Paths.get(fixture).toFile())
                                        .required("scenarios")
                                        .spliterator(),
                                false)
                        .filter(s -> s.path("name").asText().equals("listBuckets-listed"))
                        .findFirst()
                        .get();
        java.util.concurrent.atomic.AtomicInteger calls =
                new java.util.concurrent.atomic.AtomicInteger();
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        List<String> signedDates = new java.util.concurrent.CopyOnWriteArrayList<>();
        server.createContext(
                "/gateway/buckets",
                exchange -> {
                    String date = exchange.getRequestHeaders().getFirst("X-Qiniu-Date");
                    String auth = exchange.getRequestHeaders().getFirst("Authorization");
                    boolean valid =
                            "GET".equals(exchange.getRequestMethod())
                                    && exchange.getRequestURI().getRawQuery() == null
                                    && date != null
                                    && date.matches("[0-9]{8}T[0-9]{6}Z")
                                    && auth != null
                                    && auth.startsWith("Qiniu test-access-key:");
                    int status = valid ? (calls.getAndIncrement() == 0 ? 503 : 200) : 403;
                    if (valid) signedDates.add(date);
                    byte[] body =
                            scenario.required("exchanges")
                                    .required(0)
                                    .required("body")
                                    .asText()
                                    .getBytes(StandardCharsets.UTF_8);
                    try {
                        exchange.sendResponseHeaders(status, body.length);
                        exchange.getResponseBody().write(body);
                    } finally {
                        exchange.close();
                    }
                });
        server.start();
        try {
            String baseUrl = "http://127.0.0.1:" + server.getAddress().getPort() + "/gateway";
            QiniuClient provider = QiniuClient.fromProject(exampleProject(baseUrl), "qiniu");
            ListBucketsOutput value =
                    read(
                            new ListBucketsFlow(provider.listBuckets()),
                            QiniuClient.JSON.treeToValue(
                                    scenario.required("input"),
                                    ListBucketsFlow.BucketListRequest.class),
                            ListBucketsOutput.class);
            assertEquals(
                    scenario.required("expected").required("output"),
                    QiniuClient.JSON.readTree(QiniuClient.JSON.writeValueAsBytes(value)));
            assertEquals(2, calls.get());
            assertEquals(2, signedDates.size());
        } finally {
            server.stop(0);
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
                        new FutureTask<>(
                                () -> {
                                    worker.start();
                                    return null;
                                });
                new Thread(serving, "qiniu-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "qiniu-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                value = result.getSingleOutput(output);
            }
            serving.get(30, TimeUnit.SECONDS);
            return value;
        }
    }

    static LoadedProject exampleProject(String baseUrl) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("qiniu-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("access_key", "test-access-key")
                        .put("secret_key", "test-secret-key");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("qiniu", "qiniu"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "qiniu",
                        "qiniu",
                        "github.com/superdurable/dex-connectors-library/connectors/qiniu/go",
                        "qiniu",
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
