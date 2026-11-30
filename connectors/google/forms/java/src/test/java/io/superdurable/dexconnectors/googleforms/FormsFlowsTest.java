// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleforms;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.googleforms.FormsModels.*;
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
class FormsFlowsTest {
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void registeredResourceFlowsUseTheConfiguredOrigin(@TempDir Path cacheDirectory)
            throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (ResourceApi api = new ResourceApi()) {
            LoadedProject project = project(api.origin());
            List<Flow<?>> registered =
                    FormsWorker.registeredFlows(
                            FormsClient.fromProject(project, "google-forms-intake"));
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
                new Thread(serving, "google-forms-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                verify(
                        client,
                        GetFormFlow.class.cast(flows.get(GetFormFlow.class)),
                        GetFormInput.class,
                        Form.class,
                        api.select("getForm"));
                verify(
                        client,
                        GetResponseFlow.class.cast(flows.get(GetResponseFlow.class)),
                        GetResponseInput.class,
                        FormResponse.class,
                        api.select("getResponse"));
                verify(
                        client,
                        ListResponsesFlow.class.cast(flows.get(ListResponsesFlow.class)),
                        ListResponsesInput.class,
                        ResponsePage.class,
                        api.select("listResponses"));
            }
            serving.get(30, TimeUnit.SECONDS);
            assertEquals(6, api.requests.get());
            assertNull(api.unexpected.get());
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
                scenario.required("expected").required("output"),
                JSON.valueToTree(result.getSingleOutput(output)));
    }

    private static LoadedProject project(String origin) throws Exception {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("resource-reads", "preview");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        ObjectNode material =
                JSON.createObjectNode()
                        .put("oauth_client_id", "synthetic-client-id")
                        .put("oauth_client_secret", "synthetic-secret")
                        .put("access_token", "forms-token-SENTINEL")
                        .put("refresh_token", "test-refresh-token");
        connections.replaceCredential(
                new ConnectionKey("google-forms", "google-forms-intake"),
                0,
                new CredentialMaterial(
                        material,
                        Rfc3339NanoTimestamp.fromInstant(Instant.now().plusSeconds(3600)),
                        "oauth2"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ObjectNode settings = JSON.createObjectNode().put("endpoint", origin);
        configs.writeConfiguration(
                0,
                Configuration.newBuilder(scope, 1)
                        .addConnection(
                                new ConnectionConfiguration(
                                        "google-forms",
                                        "google-forms-intake",
                                        "example",
                                        "google",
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
                                            "../../../../conformance/connectors/google/forms/scenarios.json"));
            for (JsonNode scenario : JSON.readTree(fixture.toFile()).required("scenarios")) {
                String name = scenario.required("operation").asText();
                if (!scenario.path("expected").path("failureKind").asText().isEmpty()
                        || scenario.path("exchanges").size() != 1) continue;
                if (scenarios.putIfAbsent(name, scenario) != null) continue;
            }
            assertEquals(3, scenarios.size());
            server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
            server.createContext("/", this::respond);
            server.start();
        }

        JsonNode select(String operation) {
            JsonNode scenario = scenarios.get(operation);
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
                            && path.equals("/v1" + response.required("path").asText())
                            && request.getRequestMethod().equals("GET");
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
