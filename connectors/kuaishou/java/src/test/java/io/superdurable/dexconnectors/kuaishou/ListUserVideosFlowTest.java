// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaishou;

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
class ListUserVideosFlowTest {

    @TempDir Path directory;

    @Test
    void retriesAndReturnsListUserVideos() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/kuaishou/scenarios.json");
        JsonNode scenario =
                java.util.stream.StreamSupport.stream(
                                KuaishouClient.JSON
                                        .readTree(Paths.get(fixture).toFile())
                                        .required("scenarios")
                                        .spliterator(),
                                false)
                        .filter(
                                s ->
                                        s.path("name")
                                                .asText()
                                                .equals("listUserVideos-signed-maximum"))
                        .findFirst()
                        .get();
        java.util.concurrent.atomic.AtomicInteger calls =
                new java.util.concurrent.atomic.AtomicInteger();
        com.sun.net.httpserver.HttpServer server =
                com.sun.net.httpserver.HttpServer.create(
                        new java.net.InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext(
                "/",
                request -> {
                    try {
                        boolean valid =
                                "GET".equals(request.getRequestMethod())
                                        && "/openapi/photo/list?access_token=token456&app_id=app123&count=20&cursor=priorID"
                                                .equals(request.getRequestURI().toString())
                                        && "application/json"
                                                .equals(
                                                        request.getRequestHeaders()
                                                                .getFirst("Accept"));
                        int status = !valid ? 400 : calls.getAndIncrement() == 0 ? 503 : 200;
                        byte[] body =
                                scenario.required("exchanges")
                                        .required(0)
                                        .required("body")
                                        .asText()
                                        .getBytes(java.nio.charset.StandardCharsets.UTF_8);
                        request.sendResponseHeaders(status, body.length);
                        request.getResponseBody().write(body);
                    } finally {
                        request.close();
                    }
                });
        server.start();
        try {
            KuaishouClient provider =
                    KuaishouClient.fromProject(
                            exampleProject("http://127.0.0.1:" + server.getAddress().getPort()),
                            "kuaishou");
            UserVideosPage value =
                    read(
                            new ListUserVideosFlow(provider.listUserVideos()),
                            KuaishouClient.JSON.treeToValue(
                                    scenario.required("input"), ListUserVideosInput.class),
                            UserVideosPage.class);
            assertEquals(
                    scenario.required("expected").required("output"),
                    KuaishouClient.JSON.readTree(KuaishouClient.JSON.writeValueAsBytes(value)));
            assertEquals(2, calls.get());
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
                new Thread(serving, "kuaishou-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "kuaishou-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                value = result.getSingleOutput(output);
            }
            serving.get(30, TimeUnit.SECONDS);
            return value;
        }
    }

    static LoadedProject exampleProject(String origin) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("kuaishou-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode().put("appID", "app123").put("accessToken", "token456");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("kuaishou", "kuaishou"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "kuaishou",
                        "kuaishou",
                        "github.com/superdurable/dex-connectors-library/connectors/kuaishou/go",
                        "kuaishou",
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
