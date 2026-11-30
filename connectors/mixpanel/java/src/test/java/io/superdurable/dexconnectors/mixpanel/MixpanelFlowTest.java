// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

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
class MixpanelFlowTest {

    @TempDir Path directory;

    @Test
    void retriesAllOperationsWithTheProjectConnection() throws Exception {
        JsonNode scenarios =
                MixpanelClient.JSON
                        .readTree(
                                Paths.get(
                                                System.getenv()
                                                        .getOrDefault(
                                                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                                                "../../../conformance/connectors/mixpanel/scenarios.json"))
                                        .toFile())
                        .required("scenarios");
        Map<String, JsonNode> cases = new HashMap<>(), exchanges = new HashMap<>();
        for (JsonNode scenario : scenarios) {
            if (!scenario.required("name").asText().endsWith("-success")) continue;
            cases.put(scenario.required("operation").asText(), scenario);
            JsonNode exchange = scenario.required("exchanges").get(0);
            exchanges.put(exchange.required("path").asText(), exchange);
        }
        Map<String, List<String>> bodies = new java.util.concurrent.ConcurrentHashMap<>();
        com.sun.net.httpserver.HttpServer server =
                com.sun.net.httpserver.HttpServer.create(
                        new java.net.InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext(
                "/",
                request -> {
                    try {
                        String path = request.getRequestURI().getPath();
                        JsonNode fixture = exchanges.get(path);
                        if (fixture == null
                                || !request.getRequestMethod()
                                        .equals(fixture.get("method").asText())
                                || !fixture.at("/requestHeaders/Authorization/0")
                                        .asText()
                                        .equals(
                                                request.getRequestHeaders()
                                                        .getFirst("Authorization"))) {
                            request.sendResponseHeaders(401, -1);
                            return;
                        }
                        byte[] input = readBody(request.getRequestBody());
                        List<String> attempts =
                                bodies.computeIfAbsent(path, ignored -> new ArrayList<>());
                        attempts.add(MixpanelWire.utf8(input));
                        if (attempts.size() == 1) {
                            request.sendResponseHeaders(503, -1);
                            return;
                        }
                        byte[] payload =
                                fixture.required("body")
                                        .asText()
                                        .getBytes(java.nio.charset.StandardCharsets.UTF_8);
                        request.sendResponseHeaders(200, payload.length);
                        request.getResponseBody().write(payload);
                    } finally {
                        request.close();
                    }
                });
        server.start();
        try {
            MixpanelClient provider =
                    MixpanelClient.fromProject(
                            exampleProject("http://127.0.0.1:" + server.getAddress().getPort()),
                            "mixpanel");
            verify(
                    cases.get("trackEvent"),
                    new TrackEventFlow(provider.trackEvent()),
                    TrackEventFlow.Request.class,
                    EventImportResult.class);
            verify(
                    cases.get("exportEvents"),
                    new ExportEventsFlow(provider.exportEvents()),
                    ExportEventsFlow.Request.class,
                    ExportedEvents.class);
            verify(
                    cases.get("queryProfiles"),
                    new QueryProfilesFlow(provider.queryProfiles()),
                    QueryProfilesFlow.Request.class,
                    QueriedProfiles.class);
            verify(
                    cases.get("listSavedCohorts"),
                    new ListSavedCohortsFlow(provider.listSavedCohorts()),
                    ListSavedCohortsFlow.Request.class,
                    SavedCohorts.class);
            assertEquals(4, bodies.size());
            for (List<String> attempts : bodies.values()) {
                assertEquals(2, attempts.size());
                assertEquals(attempts.get(0), attempts.get(1));
            }
            String insertID =
                    MixpanelClient.JSON
                            .readTree(bodies.get("/import").get(0))
                            .at("/0/properties/$insert_id")
                            .asText();
            assertTrue(insertID.matches("[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"));
        } finally {
            server.stop(0);
        }
    }

    private static byte[] readBody(java.io.InputStream in) throws IOException {
        java.io.ByteArrayOutputStream bytes = new java.io.ByteArrayOutputStream();
        byte[] buffer = new byte[8192];
        int count;
        while ((count = in.read(buffer)) != -1) bytes.write(buffer, 0, count);
        return bytes.toByteArray();
    }

    private <I, O> void verify(
            JsonNode scenario, Flow<I> flow, Class<I> inputType, Class<O> outputType)
            throws Exception {
        O value =
                read(
                        flow,
                        MixpanelClient.JSON.treeToValue(scenario.required("input"), inputType),
                        outputType);
        assertEquals(
                scenario.at("/expected/output"),
                MixpanelClient.JSON.readTree(MixpanelClient.JSON.writeValueAsBytes(value)));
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
                new Thread(serving, "mixpanel-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "mixpanel-" + UUID.randomUUID();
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
        Scope scope = new Scope("mixpanel-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("service_account_username", "service-user")
                        .put("service_account_secret", "service-secret");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("mixpanel", "mixpanel"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "mixpanel",
                        "mixpanel",
                        "github.com/superdurable/dex-connectors-library/connectors/mixpanel/go",
                        "mixpanel",
                        json.createObjectNode()
                                .put("baseUrl", origin)
                                .put("exportBaseUrl", origin + "/api/2.0")
                                .put("queryBaseUrl", origin + "/api/query")
                                .put("projectId", 12345)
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
