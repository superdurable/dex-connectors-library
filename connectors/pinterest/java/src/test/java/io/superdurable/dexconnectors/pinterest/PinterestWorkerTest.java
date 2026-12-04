// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.*;

@Tag("dex-dev")
class PinterestWorkerTest {
    @TempDir Path directory;

    @Test
    void allQueriesRetryAndReturnRecordedMetadata() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/pinterest/scenarios.json");
        Map<String, JsonNode> rows = new LinkedHashMap<>();
        for (JsonNode row :
                PinterestClient.JSON.readTree(Paths.get(fixture).toFile()).required("scenarios")) {
            String op = row.required("operation").asText(),
                    branch = row.required("expected").required("branch").asText();
            if (branch.equals("found") || branch.equals("listed")) {
                rows.putIfAbsent(op, row);
            }
        }
        assertEquals(7, rows.size());
        RecordedCatalog catalog = new RecordedCatalog(rows);
        PinterestClient provider = PinterestClient.fromProject(project(), "pinterest", catalog);
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        List<Flow<?>> flows = PinterestWorker.flows(provider);
        Registry registry = new Registry(flows);
        FutureTask<Void> serving;
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        directory.resolve("blobs").toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address))) {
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
                new Thread(serving, "pinterest-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                check(
                        client,
                        registered(flows, GetBoardFlow.class),
                        GetBoardFlow.Request.class,
                        rows.get("getBoard"),
                        Board.class);
                check(
                        client,
                        registered(flows, GetPinFlow.class),
                        GetPinFlow.Request.class,
                        rows.get("getPin"),
                        Pin.class);
                check(
                        client,
                        registered(flows, ListBoardsFlow.class),
                        ListBoardsFlow.Request.class,
                        rows.get("listBoards"),
                        BoardsPage.class);
                check(
                        client,
                        registered(flows, ListBoardPinsFlow.class),
                        ListBoardPinsFlow.Request.class,
                        rows.get("listBoardPins"),
                        PinsPage.class);
                check(
                        client,
                        registered(flows, ListBoardSectionsFlow.class),
                        ListBoardSectionsFlow.Request.class,
                        rows.get("listBoardSections"),
                        BoardSectionsPage.class);
                check(
                        client,
                        registered(flows, ListBoardSectionPinsFlow.class),
                        ListBoardSectionPinsFlow.Request.class,
                        rows.get("listBoardSectionPins"),
                        PinsPage.class);
                check(
                        client,
                        registered(flows, ListPinsFlow.class),
                        ListPinsFlow.Request.class,
                        rows.get("listPins"),
                        PinsPage.class);
            }
            serving.get(30, TimeUnit.SECONDS);
        }
        assertEquals(8, catalog.requests);
    }

    private static <F extends Flow<?>> F registered(List<Flow<?>> flows, Class<F> type) {
        return flows.stream()
                .filter(type::isInstance)
                .map(type::cast)
                .findFirst()
                .orElseThrow(AssertionError::new);
    }

    private static <I, O> void check(
            Client client, Flow<I> flow, Class<I> input, JsonNode row, Class<O> output)
            throws Exception {
        String id = "pinterest-" + UUID.randomUUID();
        client.startFlow(flow, id, PinterestClient.JSON.treeToValue(row.required("input"), input));
        FlowResult result = client.waitForFlow(id, Duration.ofSeconds(40));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        JsonNode metadata =
                PinterestClient.JSON.readTree(
                        PinterestClient.JSON.writeValueAsBytes(result.getSingleOutput(output)));
        assertEquals(row.required("expected").required("output"), metadata);
    }

    private static final class RecordedCatalog implements ProviderHttpTransport {
        final Map<String, JsonNode> responses = new HashMap<>();
        boolean interrupted;
        int requests;

        RecordedCatalog(Map<String, JsonNode> rows) {
            for (JsonNode row : rows.values()) {
                JsonNode exchange = row.required("exchanges").get(0);
                Map<String, List<String>> params = new HashMap<>();
                exchange.path("query")
                        .fields()
                        .forEachRemaining(
                                field ->
                                        params.put(
                                                field.getKey(),
                                                Collections.singletonList(
                                                        field.getValue().get(0).asText())));
                String query = ProviderHttp.encodeQueryValues(params);
                responses.put(
                        "https://api.pinterest.com"
                                + exchange.required("path").asText()
                                + (query.isEmpty() ? "" : "?" + query),
                        exchange);
            }
        }

        public synchronized ProviderHttpResponse send(ProviderHttpRequest request)
                throws java.io.IOException {
            requests++;
            assertEquals("GET", request.getMethod());
            assertEquals("Bearer test-pinterest-token", request.getHeaders().get("Authorization"));
            JsonNode exchange = responses.get(request.getUrl());
            assertNotNull(exchange, request.getUrl());
            if (request.getUrl().contains("/v5/pins?") && !interrupted) {
                interrupted = true;
                return ProviderHttpResponse.buffered(503, null, new byte[0]);
            }
            return ProviderHttpResponse.buffered(
                    200, null, exchange.required("body").asText().getBytes(StandardCharsets.UTF_8));
        }
    }

    static LoadedProject project() throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("pinterest-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("access_token", "test-pinterest-token")
                        .put("oauth_client_id", "example-id")
                        .put("oauth_client_secret", "example-secret")
                        .put("refresh_token", "example-refresh");
        new ConnectionStore(objects, scope)
                .replaceCredential(
                        new ConnectionKey("pinterest", "pinterest"),
                        0,
                        new CredentialMaterial(
                                credentials,
                                io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp.fromInstant(
                                        java.time.Instant.now().plusSeconds(3600)),
                                "oauth2"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "pinterest",
                        "pinterest",
                        "github.com/superdurable/dex-connectors-library/connectors/pinterest/go",
                        "pinterest",
                        json.createObjectNode()
                                .put("timeout", "14.5s500ms")
                                .put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
