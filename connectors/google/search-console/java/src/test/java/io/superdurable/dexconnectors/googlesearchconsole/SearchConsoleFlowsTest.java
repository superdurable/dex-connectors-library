// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlesearchconsole;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.googlesearchconsole.SearchConsoleModels.*;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;

@Tag("dex-dev")
class SearchConsoleFlowsTest {
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void registeredResourceFlowsUseTheConfiguredOrigin(@TempDir Path cacheDirectory)
            throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (ResourceApi sites = new ResourceApi();
                ResourceApi inspection = new ResourceApi()) {
            LoadedProject project = project(sites.origin(), inspection.origin());
            List<Flow<?>> registered =
                    SearchConsoleWorker.registeredFlows(
                            SearchConsoleClient.fromProject(project, "google-search-console"));
            Map<Class<?>, Flow<?>> flows = new HashMap<>();
            for (Flow<?> flow : registered) flows.put(flow.getClass(), flow);
            Registry registry = new Registry(registered);
            FutureTask<Void> serving;
            try (BlobCache cache =
                            BlobCache.open(
                                    new BlobCacheConfig(cacheDirectory.toString(), 16L << 20));
                    Client client = new Client(registry, cache, new ClientOptions(address));
                    Worker worker =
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
                new Thread(serving, "google-search-console-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                verify(
                        client,
                        ListSitesFlow.class.cast(flows.get(ListSitesFlow.class)),
                        ListSitesInput.class,
                        SitesPage.class,
                        sites.select("listSites"));
                verify(
                        client,
                        GetSiteFlow.class.cast(flows.get(GetSiteFlow.class)),
                        GetSiteInput.class,
                        Site.class,
                        sites.select("getSite"));
                verify(
                        client,
                        QuerySearchAnalyticsFlow.class.cast(
                                flows.get(QuerySearchAnalyticsFlow.class)),
                        QuerySearchAnalyticsInput.class,
                        SearchAnalyticsResult.class,
                        sites.select("querySearchAnalytics"));
                verify(
                        client,
                        ListSitemapsFlow.class.cast(flows.get(ListSitemapsFlow.class)),
                        ListSitemapsInput.class,
                        SitemapsPage.class,
                        sites.select("listSitemaps"));
                verify(
                        client,
                        GetSitemapFlow.class.cast(flows.get(GetSitemapFlow.class)),
                        GetSitemapInput.class,
                        Sitemap.class,
                        sites.select("getSitemap"));
                verify(
                        client,
                        InspectURLFlow.class.cast(flows.get(InspectURLFlow.class)),
                        InspectURLInput.class,
                        URLInspectionResult.class,
                        inspection.select("inspectURL"));
            }
            serving.get(30, TimeUnit.SECONDS);
            assertEquals(10, sites.requests.get());
            assertEquals(2, inspection.requests.get());
            assertNull(sites.unexpected.get());
            assertNull(inspection.unexpected.get());
        }
    }

    private static <I> void verify(
            Client client, Flow<I> flow, Class<I> input, Class<?> output, JsonNode scenario)
            throws Exception {
        String id = flow.getFlowType() + "-" + UUID.randomUUID();
        client.startFlow(flow, id, JSON.treeToValue(scenario.required("input"), input));
        FlowResult result = client.waitForFlow(id, Duration.ofSeconds(30));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        assertEquals(
                JSON.readTree(
                        JSON.writeValueAsBytes(
                                JSON.treeToValue(
                                        scenario.required("expected").required("output"), output))),
                JSON.readTree(JSON.writeValueAsBytes(result.getSingleOutput(output))));
    }

    private static LoadedProject project(String sitesOrigin, String inspectionOrigin)
            throws Exception {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("resource-reads", "preview");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        ObjectNode material =
                JSON.createObjectNode()
                        .put("oauth_client_id", "synthetic-client-id")
                        .put("oauth_client_secret", "synthetic-secret")
                        .put("access_token", "test-search-console-token")
                        .put("refresh_token", "test-refresh-token");
        connections.replaceCredential(
                new ConnectionKey("google-search-console", "google-search-console"),
                0,
                new CredentialMaterial(
                        material,
                        Rfc3339NanoTimestamp.fromInstant(Instant.now().plusSeconds(3600)),
                        "oauth2"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ObjectNode settings =
                JSON.createObjectNode()
                        .put("baseUrl", sitesOrigin)
                        .put("inspectionBaseUrl", inspectionOrigin);
        configs.writeConfiguration(
                0,
                Configuration.newBuilder(scope, 1)
                        .addConnection(
                                new ConnectionConfiguration(
                                        "google-search-console",
                                        "google-search-console",
                                        "example",
                                        "google-search-console",
                                        settings))
                        .build());
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(1), null);
    }

    private static final class ResourceApi implements AutoCloseable {
        final Map<String, JsonNode> scenarios = new HashMap<>();
        volatile JsonNode expected;
        final AtomicInteger attempt = new AtomicInteger();
        final AtomicInteger requests = new AtomicInteger();
        final AtomicReference<String> unexpected = new AtomicReference<>();
        final HttpServer server;

        ResourceApi() throws Exception {
            Path fixture =
                    Paths.get(
                            System.getenv()
                                    .getOrDefault(
                                            "CONNECTOR_CONFORMANCE_FIXTURE",
                                            "../../../../conformance/connectors/google/search-console/scenarios.json"));
            for (JsonNode scenario : JSON.readTree(fixture.toFile()).required("scenarios")) {
                String name = scenario.required("operation").asText();
                if (!scenario.path("expected").path("failureKind").asText().isEmpty()
                        || scenario.path("exchanges").size() != 1) continue;
                if (scenarios.putIfAbsent(name, scenario) != null) continue;
            }
            assertEquals(6, scenarios.size());
            server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
            server.createContext("/", this::respond);
            server.start();
        }

        JsonNode select(String operation) throws IOException {
            JsonNode scenario = scenarios.get(operation).deepCopy();
            if (operation.equals("getSitemap")) {
                ObjectNode exchange = (ObjectNode) scenario.required("exchanges").get(0);
                ObjectNode result = (ObjectNode) scenario.required("expected").required("output");
                ObjectNode provider =
                        (ObjectNode) JSON.readTree(exchange.required("body").textValue());
                provider.put("errors", Long.MAX_VALUE).put("warnings", "9007199254740993");
                result.put("errors", Long.MAX_VALUE).put("warnings", 9007199254740993L);
                exchange.put("body", provider.toString());
            }
            expected = scenario.required("exchanges").get(0);
            attempt.set(0);
            return scenario;
        }

        String origin() {
            return "http://127.0.0.1:" + server.getAddress().getPort();
        }

        void respond(HttpExchange request) throws IOException {
            String path = request.getRequestURI().getPath();
            JsonNode response = expected;
            requests.incrementAndGet();
            boolean valid =
                    response != null
                            && path.equals(response.required("path").asText())
                            && request.getRequestMethod()
                                    .equals(response.required("method").asText());
            Map<String, List<String>> query = new HashMap<>();
            String wire = request.getRequestURI().getRawQuery();
            if (wire != null)
                for (String pair : wire.split("&")) {
                    String[] kv = pair.split("=", 2);
                    query.computeIfAbsent(URLDecoder.decode(kv[0], "UTF-8"), k -> new ArrayList<>())
                            .add(URLDecoder.decode(kv[1], "UTF-8"));
                }
            valid &=
                    JSON.valueToTree(query)
                            .equals(
                                    response.has("query")
                                            ? response.get("query")
                                            : JSON.createObjectNode());
            if (valid) {
                java.util.Iterator<Map.Entry<String, JsonNode>> headers =
                        response.required("requestHeaders").fields();
                while (headers.hasNext()) {
                    Map.Entry<String, JsonNode> header = headers.next();
                    valid &=
                            header.getValue()
                                    .get(0)
                                    .asText()
                                    .equals(request.getRequestHeaders().getFirst(header.getKey()));
                }
                JsonNode actual = JSON.readTree(request.getRequestBody());
                valid &=
                        response.has("requestBody")
                                ? response.required("requestBody").equals(actual)
                                : actual == null || actual.isMissingNode();
            }
            if (!valid) unexpected.set(path);
            int status =
                    valid
                            ? (attempt.incrementAndGet() == 1
                                    ? 503
                                    : response.required("status").asInt())
                            : 400;
            byte[] bytes =
                    (status == 200 || status == 201)
                            ? response.path("body").asText("").getBytes(StandardCharsets.UTF_8)
                            : new byte[0];
            try {
                request.sendResponseHeaders(status, status == 204 ? -1 : bytes.length);
                if (bytes.length > 0) request.getResponseBody().write(bytes);
            } finally {
                request.close();
            }
        }

        public void close() {
            server.stop(0);
        }
    }
}
