// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wecom;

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
class WeComFlowTest {

    @TempDir Path directory;

    @Test
    void retrySendGroupRobotMessage() throws Exception {
        try (Fixture api = new Fixture("sendGroupRobotMessage-sent-text")) {
            SentGroupRobotMessage value =
                    read(
                            new SendGroupRobotMessageFlow(api.client.sendGroupRobotMessage()),
                            WeComClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    SendGroupRobotMessageInput.class),
                            SentGroupRobotMessage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    WeComClient.JSON.readTree(WeComClient.JSON.writeValueAsBytes(value)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retrySendApplicationMessage() throws Exception {
        try (Fixture api = new Fixture("sendApplicationMessage-sent-text")) {
            SentApplicationMessage value =
                    read(
                            new SendApplicationMessageFlow(api.client.sendApplicationMessage()),
                            WeComClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    SendApplicationMessageInput.class),
                            SentApplicationMessage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    WeComClient.JSON.readTree(WeComClient.JSON.writeValueAsBytes(value)));
            assertEquals(4, api.sent.get());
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
                new Thread(serving, "wecom-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "wecom-" + UUID.randomUUID();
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
        final WeComClient client;

        final JsonNode scenario;
        final boolean application;
        byte[] firstPost;

        Fixture(String operation) throws Exception {
            application = operation.startsWith("sendApplicationMessage");
            String fixture =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../../conformance/connectors/tencent/wecom/scenarios.json");
            scenario =
                    java.util.stream.StreamSupport.stream(
                                    WeComClient.JSON
                                            .readTree(Paths.get(fixture).toFile())
                                            .required("scenarios")
                                            .spliterator(),
                                    false)
                            .filter(row -> operation.equals(row.required("name").asText()))
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            client =
                    WeComClient.fromProject(
                            exampleProject(origin, application),
                            application ? "wecom-app" : "wecom-robot");
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                int attempt = sent.incrementAndGet();
                JsonNode recorded =
                        scenario.required("exchanges")
                                .required(application && attempt % 2 == 0 ? 1 : 0);
                int status =
                        !application && attempt == 1 ? 503 : recorded.required("status").asInt();
                assertEquals(recorded.required("method").asText(), exchange.getRequestMethod());
                assertEquals(
                        recorded.required("path").asText(), exchange.getRequestURI().getPath());
                if (recorded.has("requestBody")) {
                    java.io.ByteArrayOutputStream body = new java.io.ByteArrayOutputStream();
                    byte[] buffer = new byte[4096];
                    int length;
                    while ((length = exchange.getRequestBody().read(buffer)) != -1)
                        body.write(buffer, 0, length);
                    if (application) {
                        if (firstPost == null) firstPost = body.toByteArray();
                        else assertArrayEquals(firstPost, body.toByteArray());
                    }
                    assertEquals(
                            recorded.required("requestBody"),
                            WeComClient.JSON.readTree(body.toByteArray()));
                }
                Map<String, List<String>> params = new TreeMap<>();
                String query = exchange.getRequestURI().getRawQuery();
                if (query != null) {
                    for (String pair : query.split("&")) {
                        String[] parts = pair.split("=", 2);
                        params.computeIfAbsent(parts[0], k -> new ArrayList<>()).add(parts[1]);
                    }
                }
                assertEquals(
                        recorded.has("query")
                                ? application && attempt == 4
                                        ? WeComClient.JSON
                                                .createObjectNode()
                                                .set(
                                                        "access_token",
                                                        WeComClient.JSON
                                                                .createArrayNode()
                                                                .add("second-token-private"))
                                        : recorded.get("query")
                                : WeComClient.JSON.createObjectNode(),
                        WeComClient.JSON.valueToTree(params));
                String body = recorded.required("body").asText();
                if (application && attempt == 2) body = "{\"errcode\":42001}";
                if (application && attempt == 3)
                    body = body.replace("REDACTED_ACCESS_TOKEN", "second-token-private");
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

    static LoadedProject exampleProject(String origin, boolean application) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("wecom-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("auth_method", "group-robot")
                        .put("webhook_key", "REDACTED-WEBHOOK-KEY");
        String method = application ? "application" : "group-robot",
                name = application ? "wecom-app" : "wecom-robot";
        if (application)
            credentials =
                    json.createObjectNode()
                            .put("auth_method", method)
                            .put("corp_id", "ww1a2b3c4d5e6f7a8b")
                            .put("agent_id", "1000002")
                            .put("corp_secret", "REDACTED_CORP_SECRET");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("wecom", name),
                0,
                new CredentialMaterial(credentials, null, method));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "wecom",
                        name,
                        "github.com/superdurable/dex-connectors-library/connectors/tencent/wecom/go",
                        "wecom",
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
