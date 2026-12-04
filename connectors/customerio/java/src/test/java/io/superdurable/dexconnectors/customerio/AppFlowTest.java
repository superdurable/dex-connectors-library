// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.customerio;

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
class AppFlowTest {

    @TempDir Path directory;

    @Test
    void retryGetCustomersByEmail() throws Exception {
        try (Fixture api = new Fixture()) {
            CustomerLookupPage result =
                    read(
                            new GetCustomersByEmailFlow(api.client.getCustomersByEmail()),
                            new GetCustomersByEmailFlow.GetCustomersByEmailRequest(
                                    "person@example.com"),
                            CustomerLookupPage.class);
            assertEquals(
                    CustomerioClient.JSON.readTree(
                            "{\"customerIDs\": [\"a3000001\"], \"email\": \"person@example.com\"}"),
                    CustomerioClient.JSON.readTree(CustomerioClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetCampaign() throws Exception {
        try (Fixture api = new Fixture()) {
            CampaignSummary result =
                    read(
                            new GetCampaignFlow(api.client.getCampaign()),
                            new GetCampaignFlow.GetCampaignRequest(5),
                            CampaignSummary.class);
            assertEquals(
                    CustomerioClient.JSON.readTree(
                            "{\"active\": true, \"id\": 5, \"name\": \"Welcome series\", \"state\":"
                                + " \"running\"}"),
                    CustomerioClient.JSON.readTree(CustomerioClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListCampaigns() throws Exception {
        try (Fixture api = new Fixture()) {
            CampaignsPage result =
                    read(
                            new ListCampaignsFlow(api.client.listCampaigns()),
                            new ListCampaignsFlow.ListCampaignsRequest(),
                            CampaignsPage.class);
            assertEquals(
                    CustomerioClient.JSON.readTree(
                            "{\"campaigns\": [{\"active\": true, \"id\": 5, \"name\": \"Welcome"
                                + " series\", \"state\": \"running\"}]}"),
                    CustomerioClient.JSON.readTree(CustomerioClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetCampaignMetrics() throws Exception {
        try (Fixture api = new Fixture()) {
            CampaignMetrics result =
                    read(
                            new GetCampaignMetricsFlow(api.client.getCampaignMetrics()),
                            new GetCampaignMetricsFlow.GetCampaignMetricsRequest(
                                    5, 1735718400, 1735804800, "days"),
                            CampaignMetrics.class);
            assertEquals(
                    CustomerioClient.JSON.readTree(
                            "{\"campaignId\": 5, \"series\": {\"delivered\": [1], \"sent\": [1]}}"),
                    CustomerioClient.JSON.readTree(CustomerioClient.JSON.writeValueAsBytes(result)));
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
                        new FutureTask<>(
                                () -> {
                                    worker.start();
                                    return null;
                                });
                new Thread(serving, "customerio-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "customerio-" + UUID.randomUUID();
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
        final CustomerioClient client;

        Fixture() throws Exception {
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            client = CustomerioClient.fromProject(exampleProject(origin), "customerio");
            server.createContext("/v1", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                assertEquals(
                        "Bearer sample-customerio-private-key",
                        exchange.getRequestHeaders().getFirst("Authorization"));
                int attempt = sent.incrementAndGet();
                int status = attempt == 1 ? 503 : 200;
                String body;
                switch (exchange.getRequestURI().toString()) {
                    case "/v1/customers?email=person%40example.com":
                        body =
                                "{\"results\":[{\"cio_id\":\"a3000001\",\"email\":\"person@example.com\",\"id\":2}]}";
                        break;
                    case "/v1/campaigns/5":
                        body =
                                "{\"campaign\":{\"id\":5,\"name\":\"Welcome"
                                    + " series\",\"active\":true,\"state\":\"running\"}}";
                        break;
                    case "/v1/campaigns":
                        body =
                                "{\"campaigns\":[{\"id\":5,\"name\":\"Welcome"
                                    + " series\",\"active\":true,\"state\":\"running\"}]}";
                        break;
                    case "/v1/campaigns/5/metrics?end=1735804800&res=days&start=1735718400&version=2":
                        body = "{\"metric\":{\"series\":{\"sent\":[1],\"delivered\":[1]}}}";
                        break;
                    default:
                        throw new AssertionError("Unexpected App API route");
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

    static LoadedProject exampleProject(String origin) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("customerio-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode().put("privateKey", "sample-customerio-private-key");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("customerio", "customerio"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "customerio",
                        "customerio",
                        "github.com/superdurable/dex-connectors-library/connectors/customerio/go",
                        "customerio",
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
