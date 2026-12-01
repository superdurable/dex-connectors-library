// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;

@Tag("dex-dev")
class PipedriveWorkerTest {
    @TempDir Path directory;

    @Test
    void crmOperationsRetryAndUpsertResumesAConfirmedIdentity() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/pipedrive/scenarios.json");
        Map<String, JsonNode> rows = new HashMap<>();
        for (JsonNode row :
                PipedriveClient.JSON.readTree(Paths.get(fixture).toFile()).required("scenarios")) {
            String operation = row.required("operation").asText();
            String name = row.required("name").asText();
            if (name.equals(operation + "-success")) rows.put(operation, row);
            if ("upsertObject-accepted-readback-get-503".equals(name)
                    || "upsertObject-update-success".equals(name)) rows.put(name, row);
        }
        List<String> operations =
                Arrays.asList(
                        "getObject",
                        "searchObjects",
                        "listObjects",
                        "createObject",
                        "updateObject");
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        Map<String, RecordedReply> exchanges = new HashMap<>();
        for (String operation : operations) {
            assertNotNull(rows.get(operation), operation);
            RecordedReply recorded =
                    new RecordedReply(rows.get(operation).required("exchanges").get(0));
            exchanges.put(recorded.key, recorded);
        }
        JsonNode acceptedUpsert = rows.get("upsertObject-accepted-readback-get-503");
        JsonNode updatedUpsert = rows.get("upsertObject-update-success");
        assertNotNull(acceptedUpsert);
        assertNotNull(updatedUpsert);
        Queue<RecordedReply> upsertSequence = new ConcurrentLinkedQueue<>();
        acceptedUpsert
                .required("exchanges")
                .forEach(exchange -> upsertSequence.add(new RecordedReply(exchange)));
        JsonNode patch = updatedUpsert.required("exchanges").get(1);
        ObjectNode readBack = patch.deepCopy();
        readBack.put("method", "GET");
        readBack.remove("requestBody");
        upsertSequence.add(new RecordedReply(readBack));
        upsertSequence.add(new RecordedReply(patch));
        AtomicInteger upsertPosts = new AtomicInteger();
        AtomicInteger unconfirmed = new AtomicInteger();
        server.createContext(
                "/api/v2/",
                request -> {
                    String key =
                            request.getRequestMethod() + " " + request.getRequestURI().toString();
                    if (request.getRequestURI().getPath().startsWith("/api/v2/persons")) {
                        RecordedReply recorded = upsertSequence.poll();
                        assertNotNull(recorded, "Unexpected upsert request " + key);
                        assertEquals(recorded.key, key);
                        if ("POST".equals(request.getRequestMethod()))
                            upsertPosts.incrementAndGet();
                        recorded.validate(request);
                        reply(
                                request,
                                recorded.exchange.required("status").asInt(),
                                recorded.exchange.required("body").asText());
                    } else if ("POST /api/v2/organizations".equals(key)) {
                        JsonNode body = PipedriveClient.JSON.readTree(request.getRequestBody());
                        assertEquals("Unconfirmed fixture", body.required("name").asText());
                        unconfirmed.incrementAndGet();
                        reply(request, 500, "{}");
                    } else {
                        RecordedReply recorded = exchanges.get(key);
                        assertNotNull(recorded, key);
                        recorded.respond(request);
                    }
                });
        server.start();
        try {
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            List<Flow<?>> flows =
                    PipedriveWorker.flows(
                            PipedriveClient.fromProject(project(origin), "pipedrive"));
            Registry registry = new Registry(flows);
            String address =
                    System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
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
                    new Thread(serving, "pipedrive-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    check(
                            client,
                            registered(flows, GetObjectFlow.class),
                            GetObjectInput.class,
                            CRMObject.class,
                            rows.get("getObject"));
                    check(
                            client,
                            registered(flows, SearchObjectsFlow.class),
                            SearchObjectsInput.class,
                            ObjectPage.class,
                            rows.get("searchObjects"));
                    check(
                            client,
                            registered(flows, ListObjectsFlow.class),
                            ListObjectsInput.class,
                            ObjectPage.class,
                            rows.get("listObjects"));
                    check(
                            client,
                            registered(flows, UpdateObjectFlow.class),
                            UpdateObjectInput.class,
                            CRMObject.class,
                            rows.get("updateObject"));
                    CreateObjectFlow create = registered(flows, CreateObjectFlow.class);
                    check(
                            client,
                            create,
                            CreateObjectInput.class,
                            CRMObject.class,
                            rows.get("createObject"));
                    ObjectNode upsertCase = updatedUpsert.deepCopy();
                    upsertCase.set("input", acceptedUpsert.required("input"));
                    check(
                            client,
                            registered(flows, UpsertObjectFlow.class),
                            UpsertObjectInput.class,
                            UpsertedObject.class,
                            upsertCase);
                    String uncertainId = "pipedrive-create-uncertain-" + UUID.randomUUID();
                    client.startFlow(
                            create,
                            uncertainId,
                            new CreateObjectInput(
                                    "organizations",
                                    Collections.singletonMap(
                                            "name",
                                            PipedriveClient.JSON
                                                    .getNodeFactory()
                                                    .textNode("Unconfirmed fixture")),
                                    Collections.emptyMap()));
                    FlowResult result = client.waitForFlow(uncertainId, Duration.ofSeconds(40));
                    assertEquals(FlowStatus.FAILED, result.getStatus());
                    assertTrue(
                            String.valueOf(result.getErrorMessage()).contains("uncertain"),
                            result.getErrorMessage());
                }
                serving.get(30, TimeUnit.SECONDS);
            }
            exchanges.forEach((key, response) -> assertEquals(2, response.attempts.get(), key));
            assertEquals(3, unconfirmed.get());
            assertEquals(1, upsertPosts.get());
            assertTrue(upsertSequence.isEmpty());
        } finally {
            server.stop(0);
        }
    }

    private static final class RecordedReply {
        final String key;
        final JsonNode exchange;
        final AtomicInteger attempts = new AtomicInteger();

        RecordedReply(JsonNode exchange) {
            this.exchange = exchange;
            Map<String, List<String>> parameters = new TreeMap<>();
            exchange.path("query")
                    .fields()
                    .forEachRemaining(
                            parameter -> {
                                List<String> values = new ArrayList<>();
                                parameter.getValue().forEach(value -> values.add(value.asText()));
                                parameters.put(parameter.getKey(), values);
                            });
            String query = ProviderHttp.encodeQueryValues(parameters);
            this.key =
                    exchange.required("method").asText()
                            + " "
                            + exchange.required("path").asText()
                            + (query.isEmpty() ? "" : "?" + query);
        }

        void validate(HttpExchange request) throws IOException {
            assertEquals("application/json", request.getRequestHeaders().getFirst("Accept"));
            assertEquals(
                    ConnectorConformanceTest.TOKEN,
                    request.getRequestHeaders().getFirst("x-api-token"));
            if (exchange.has("requestBody")) {
                assertEquals(
                        "application/json", request.getRequestHeaders().getFirst("Content-Type"));
                assertEquals(
                        exchange.required("requestBody"),
                        PipedriveClient.JSON.readTree(request.getRequestBody()));
            }
        }

        void respond(HttpExchange request) throws IOException {
            validate(request);
            if (attempts.incrementAndGet() == 1) reply(request, 503, "{}");
            else
                reply(
                        request,
                        exchange.required("status").asInt(),
                        exchange.required("body").asText());
        }
    }

    private static void reply(HttpExchange exchange, int status, String body) throws IOException {
        byte[] response = body.getBytes(StandardCharsets.UTF_8);
        exchange.getResponseHeaders().set("Content-Type", "application/json");
        exchange.sendResponseHeaders(status, response.length);
        try (OutputStream output = exchange.getResponseBody()) {
            output.write(response);
        } finally {
            exchange.close();
        }
    }

    private static <F extends Flow<?>> F registered(List<Flow<?>> flows, Class<F> type) {
        return flows.stream()
                .filter(type::isInstance)
                .map(type::cast)
                .findFirst()
                .orElseThrow(AssertionError::new);
    }

    private static <I, O> void check(
            Client client, Flow<I> flow, Class<I> input, Class<O> output, JsonNode row)
            throws Exception {
        String id = "pipedrive-" + UUID.randomUUID();
        client.startFlow(flow, id, PipedriveClient.JSON.treeToValue(row.required("input"), input));
        FlowResult result = client.waitForFlow(id, Duration.ofSeconds(40));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        JsonNode value =
                PipedriveClient.JSON.readTree(
                        PipedriveClient.JSON.writeValueAsBytes(result.getSingleOutput(output)));
        assertEquals(row.required("expected").required("output"), value);
    }

    private static LoadedProject project(String origin) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("pipedrive-example", "preview");
        ObjectNode credentials =
                PipedriveClient.JSON
                        .createObjectNode()
                        .put("auth_method", "api-token")
                        .put("api_token", ConnectorConformanceTest.TOKEN);
        new ConnectionStore(objects, scope)
                .replaceCredential(
                        new ConnectionKey("pipedrive", "pipedrive"),
                        0,
                        new CredentialMaterial(credentials, null, "api-token"));
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "pipedrive",
                        "pipedrive",
                        "github.com/superdurable/dex-connectors-library/connectors/pipedrive/go",
                        "pipedrive",
                        PipedriveClient.JSON.createObjectNode().put("endpoint", origin),
                        "api-token",
                        "");
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        Configuration configured =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(configured.getRevision()), null);
    }
}
