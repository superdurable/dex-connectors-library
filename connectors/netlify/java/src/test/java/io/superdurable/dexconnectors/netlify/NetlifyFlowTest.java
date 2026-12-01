// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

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
class NetlifyFlowTest {

    @TempDir Path directory;

    @Test
    void retryListSites() throws Exception {
        try (Fixture api = new Fixture("listSites")) {
            SitesPage result =
                    read(
                            new ListSitesFlow(api.client.listSites()),
                            NetlifyClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListSitesFlow.ListSitesRequest.class),
                            SitesPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    NetlifyClient.JSON.readTree(NetlifyClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListDeploys() throws Exception {
        try (Fixture api = new Fixture("listDeploys")) {
            DeploysPage result =
                    read(
                            new ListDeploysFlow(api.client.listDeploys()),
                            NetlifyClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListDeploysFlow.ListDeploysRequest.class),
                            DeploysPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    NetlifyClient.JSON.readTree(NetlifyClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetSite() throws Exception {
        try (Fixture api = new Fixture("getSite")) {
            Site result =
                    read(
                            new GetSiteFlow(api.client.getSite()),
                            NetlifyClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    GetSiteFlow.GetSiteRequest.class),
                            Site.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    NetlifyClient.JSON.readTree(NetlifyClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetDeploy() throws Exception {
        try (Fixture api = new Fixture("getDeploy")) {
            Deploy result =
                    read(
                            new GetDeployFlow(api.client.getDeploy()),
                            NetlifyClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    GetDeployFlow.GetDeployRequest.class),
                            Deploy.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    NetlifyClient.JSON.readTree(NetlifyClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryDeleteSite() throws Exception {
        try (Fixture api = new Fixture("deleteSite")) {
            DeletedSite result =
                    read(
                            new DeleteSiteFlow(api.client.deleteSite()),
                            NetlifyClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    DeleteSiteFlow.DeleteSiteRequest.class),
                            DeletedSite.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    NetlifyClient.JSON.readTree(NetlifyClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryCancelDeploy() throws Exception {
        try (Fixture api = new Fixture("cancelDeploy")) {
            Deploy result =
                    read(
                            new CancelDeployFlow(api.client.cancelDeploy()),
                            NetlifyClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    CancelDeployFlow.CancelDeployRequest.class),
                            Deploy.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    NetlifyClient.JSON.readTree(NetlifyClient.JSON.writeValueAsBytes(result)));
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
                new Thread(serving, "netlify-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "netlify-" + UUID.randomUUID();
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
        final NetlifyClient client;

        final JsonNode scenario;

        Fixture(String operation) throws Exception {
            String fixture =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/netlify/scenarios.json");
            scenario =
                    java.util.stream.StreamSupport.stream(
                                    NetlifyClient.JSON
                                            .readTree(Paths.get(fixture).toFile())
                                            .required("scenarios")
                                            .spliterator(),
                                    false)
                            .filter(
                                    s -> {
                                        if (!operation.equals(s.path("operation").asText()))
                                            return false;
                                        return Arrays.asList(
                                                        "found", "listed", "deleted", "cancelled")
                                                .contains(s.at("/expected/branch").asText());
                                    })
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            client = NetlifyClient.fromProject(exampleProject(origin), "netlify");
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                assertEquals(
                        "Bearer test-accesstoken",
                        exchange.getRequestHeaders().getFirst("Authorization"));
                int attempt = sent.incrementAndGet();
                boolean recordedAttempts = scenario.required("exchanges").size() > 1;
                JsonNode recorded =
                        scenario.required("exchanges").required(recordedAttempts ? attempt - 1 : 0);
                int status =
                        !recordedAttempts && attempt == 1
                                ? 503
                                : recorded.required("status").asInt();
                assertEquals(recorded.required("method").asText(), exchange.getRequestMethod());
                assertEquals(
                        recorded.required("path").asText(), exchange.getRequestURI().getPath());
                if (recorded.has("requestBody")) {
                    assertEquals(
                            "application/json",
                            exchange.getRequestHeaders().getFirst("Content-Type"));
                    assertEquals(
                            recorded.required("requestBody"),
                            NetlifyClient.JSON.readTree(exchange.getRequestBody()));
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
                                ? recorded.get("query")
                                : NetlifyClient.JSON.createObjectNode(),
                        NetlifyClient.JSON.valueToTree(params));
                String body = recorded.path("body").asText("");
                byte[] bytes = body.getBytes(java.nio.charset.StandardCharsets.UTF_8);
                exchange.sendResponseHeaders(status, status == 204 ? -1 : bytes.length);
                if (bytes.length > 0) exchange.getResponseBody().write(bytes);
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
        Scope scope = new Scope("netlify-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("access_token", "test-accesstoken");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("netlify", "netlify"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "netlify",
                        "netlify",
                        "github.com/superdurable/dex-connectors-library/connectors/netlify/go",
                        "netlify",
                        json.createObjectNode()
                                .put("baseUrl", origin)
                                .put("timeout", "15s")
                                .put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
