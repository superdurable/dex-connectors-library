// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.snowflake;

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
class SnowflakeFlowTest {

    @TempDir Path directory;

    @Test
    void retryCancelStatement() throws Exception {
        try (Fixture api = new Fixture("cancelStatement")) {
            StatementCancellation result =
                    read(
                            new CancelStatementFlow(api.client.cancelStatement()),
                            SnowflakeClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    CancelStatementFlow.CancelStatementRequest.class),
                            StatementCancellation.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    SnowflakeClient.JSON.readTree(SnowflakeClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retrySubmissionUsesSameRequestId() throws Exception {
        try (Fixture api = new Fixture("submitStatement")) {
            SubmitStatementFlow.SubmitStatementRequest request =
                    new SubmitStatementFlow.SubmitStatementRequest();
            request.accountId = api.scenario.at("/input/parameters/0").asText();
            StatementSubmission result =
                    read(
                            new SubmitStatementFlow(api.client.submitStatement()),
                            request,
                            StatementSubmission.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    SnowflakeClient.JSON.readTree(SnowflakeClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retriesAndReadsPartitionZero() throws Exception {
        try (Fixture api = new Fixture("getStatementResult")) {
            GetStatementResultFlow.GetStatementResultRequest request =
                    new GetStatementResultFlow.GetStatementResultRequest();
            request.statementHandle = api.scenario.at("/input/statementHandle").asText();
            StatementResult result =
                    read(
                            new GetStatementResultFlow(api.client.getStatementResult()),
                            request,
                            StatementResult.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    SnowflakeClient.JSON.readTree(SnowflakeClient.JSON.writeValueAsBytes(result)));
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
                new Thread(serving, "snowflake-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "snowflake-" + UUID.randomUUID();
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
        final SnowflakeClient client;

        final JsonNode scenario;
        volatile String firstRequestId;

        Fixture(String operation) throws Exception {
            String fixture =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/snowflake/scenarios.json");
            String scenarioName;
            switch (operation) {
                case "cancelStatement":
                    scenarioName = "cancel-accepted";
                    break;
                case "submitStatement":
                    scenarioName = "submit-accepted";
                    break;
                case "getStatementResult":
                    scenarioName = "result-completed";
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Snowflake test operation");
            }
            scenario =
                    java.util.stream.StreamSupport.stream(
                                    SnowflakeClient.JSON
                                            .readTree(Paths.get(fixture).toFile())
                                            .required("scenarios")
                                            .spliterator(),
                                    false)
                            .filter(row -> scenarioName.equals(row.path("name").asText()))
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            ProviderHttpClient loopback =
                    new ProviderHttpClient(
                            Duration.ofSeconds(20), AddressPolicy.PRIVATE_NETWORK_HTTP);
            client =
                    SnowflakeClient.fromProject(
                            exampleProject(),
                            "snowflake",
                            request -> {
                                java.net.URI uri = java.net.URI.create(request.getUrl());
                                assertEquals("https", uri.getScheme());
                                assertEquals(
                                        "myorg-analytics.snowflakecomputing.com", uri.getHost());
                                ProviderHttpRequest.Builder forward =
                                        ProviderHttpRequest.newBuilder(
                                                request.getMethod(),
                                                origin
                                                        + uri.getRawPath()
                                                        + (uri.getRawQuery() == null
                                                                ? ""
                                                                : "?" + uri.getRawQuery()));
                                request.getHeaders().forEach(forward::header);
                                if (request.getBody() != null) forward.body(request.getBody());
                                return loopback.send(forward.build());
                            });
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                assertEquals(
                        "Bearer pat-secret-value-0123456789",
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
                            SnowflakeClient.JSON.readTree(exchange.getRequestBody()));
                }
                Map<String, List<String>> params = new TreeMap<>();
                String query = exchange.getRequestURI().getRawQuery();
                if (query != null) {
                    for (String pair : query.split("&")) {
                        String[] parts = pair.split("=", 2);
                        params.computeIfAbsent(parts[0], k -> new ArrayList<>()).add(parts[1]);
                    }
                }
                if ("submitStatement".equals(scenario.path("operation").asText())) {
                    assertEquals(Collections.singletonList("true"), params.get("retry"));
                    assertEquals(Collections.singletonList("true"), params.get("async"));
                }
                if ("GET".equals(exchange.getRequestMethod())) {
                    assertTrue(params.isEmpty());
                } else {
                    String requestId = params.get("requestId").get(0);
                    assertEquals(requestId, UUID.fromString(requestId).toString());
                    if (attempt == 1) firstRequestId = requestId;
                    else assertEquals(firstRequestId, requestId);
                }
                assertEquals(
                        "PROGRAMMATIC_ACCESS_TOKEN",
                        exchange.getRequestHeaders()
                                .getFirst("X-Snowflake-Authorization-Token-Type"));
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

    static LoadedProject exampleProject() throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("snowflake-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("auth_method", "programmatic-access-token")
                        .put("programmatic_access_token", "pat-secret-value-0123456789");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("snowflake", "snowflake"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "snowflake",
                        "snowflake",
                        "github.com/superdurable/dex-connectors-library/connectors/snowflake/go",
                        "snowflake",
                        json.createObjectNode()
                                .put("accountIdentifier", "myorg-analytics")
                                .put("database", "ANALYTICS")
                                .put("schema", "BILLING")
                                .put("warehouse", "REPORTING_WH")
                                .put("role", "DEX_REPORTING"));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
