// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.douyin;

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
class GetBehaviorSummaryFlowTest {

    @TempDir Path directory;

    @Test
    void retriesGetBehaviorSummary() throws Exception {
        try (Fixture api = new Fixture("getBehaviorSummary")) {
            GetBehaviorSummaryOutput counts =
                    read(
                            new GetBehaviorSummaryFlow(api.client.getBehaviorSummary()),
                            new GetBehaviorSummaryInput(api.date.toString()),
                            GetBehaviorSummaryOutput.class);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    new ObjectMapper().readTree(new ObjectMapper().writeValueAsBytes(counts)));
            assertEquals(5, api.sent.get());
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
                new Thread(serving, "douyin-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "douyin-" + UUID.randomUUID();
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
        final DouyinClient client;

        final JsonNode scenario;
        final java.time.ZoneOffset offset = java.time.ZoneOffset.ofHours(8);
        final java.time.LocalDate date = java.time.LocalDate.now(offset).minusDays(2);

        Fixture(String operation) throws Exception {
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/douyin/scenarios.json");
            JsonNode recorded =
                    new ObjectMapper().readTree(Paths.get(path).toFile()).path("scenarios");
            scenario =
                    java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
                            .filter(s ->
                                    s.path("name").asText().equals(operation + "-int64-counts"))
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
                    DouyinClient.fromProject(
                            exampleProject(),
                            "douyin",
                            request -> {
                                java.net.URI url = java.net.URI.create(request.getUrl());
                                assertEquals("https", url.getScheme());
                                assertEquals("open.douyin.com", url.getHost());

                                ProviderHttpRequest.Builder redirected =
                                        ProviderHttpRequest.newBuilder(
                                                request.getMethod(),
                                                origin
                                                        + url.getRawPath()
                                                        + (url.getRawQuery() == null
                                                                ? ""
                                                                : "?" + url.getRawQuery()));
                                request.getHeaders().forEach(redirected::header);
                                return local.send(redirected.body(request.getBody()).build());
                            });
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                int attempt = sent.incrementAndGet();
                int status = 200;
                String body;
                if (attempt == 1 || attempt == 3) {
                    assertEquals("POST", exchange.getRequestMethod());
                    assertEquals("/oauth/client_token/", exchange.getRequestURI().getPath());
                    assertEquals(
                            scenario.required("exchanges").get(0).required("requestBody"),
                            DouyinClient.JSON.readTree(exchange.getRequestBody()));
                    body =
                            DouyinClient.JSON
                                    .createObjectNode()
                                    .set(
                                            "data",
                                            DouyinClient.JSON
                                                    .createObjectNode()
                                                    .put(
                                                            "access_token",
                                                            attempt == 1
                                                                    ? "old-token"
                                                                    : "fresh-token")
                                                    .put("error_code", 0)
                                                    .put("expires_in", 7200))
                                    .toString();
                } else {
                    long start = date.atStartOfDay().toEpochSecond(offset);
                    assertEquals("GET", exchange.getRequestMethod());
                    assertEquals(
                            "/api/platform/v2/data_analysis/query_behavior_data/",
                            exchange.getRequestURI().getPath());
                    assertEquals(
                            "end_time=" + (start + 86399) + "&start_time=" + start,
                            exchange.getRequestURI().getRawQuery());
                    assertEquals(
                            attempt == 2 ? "old-token" : "fresh-token",
                            exchange.getRequestHeaders().getFirst("Access-Token"));
                    if (attempt == 2) body = "{\"err_no\":28001008}";
                    else if (attempt == 4) {
                        status = 503;
                        body = "";
                    } else body = scenario.required("exchanges").get(1).required("body").asText();
                }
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
        Scope scope = new Scope("douyin-analytics", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("clientKey", "tt-test-app")
                        .put("clientSecret", "test-client-secret");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("douyin", "douyin"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "douyin",
                        "douyin",
                        "github.com/superdurable/dex-connectors-library/connectors/douyin/go",
                        "douyin",
                        json.createObjectNode().put("timeout", 0).put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
