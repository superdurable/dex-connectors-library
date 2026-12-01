// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amazonlambda;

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
class LambdaFlowTest {

    @TempDir Path directory;

    @Test
    void retryGetFunction() throws Exception {
        try (Fixture api = new Fixture("getFunction")) {
            FunctionDetails result =
                    read(
                            new GetFunctionFlow(api.client.getFunction()),
                            LambdaClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    GetFunctionFlow.GetFunctionRequest.class),
                            FunctionDetails.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    LambdaClient.JSON.readTree(LambdaClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListFunctions() throws Exception {
        try (Fixture api = new Fixture("listFunctions")) {
            FunctionPage result =
                    read(
                            new ListFunctionsFlow(api.client.listFunctions()),
                            LambdaClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListFunctionsFlow.ListFunctionsRequest.class),
                            FunctionPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    LambdaClient.JSON.readTree(LambdaClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryDeleteFunction() throws Exception {
        try (Fixture api = new Fixture("deleteFunction")) {
            FunctionWriteResult result =
                    read(
                            new DeleteFunctionFlow(api.client.deleteFunction()),
                            LambdaClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    DeleteFunctionFlow.DeleteFunctionRequest.class),
                            FunctionWriteResult.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    LambdaClient.JSON.readTree(LambdaClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
        }
    }

    @Test
    void retryUpdateFunctionDescription() throws Exception {
        try (Fixture api = new Fixture("updateFunctionDescription")) {
            FunctionDetails result =
                    read(
                            new UpdateFunctionDescriptionFlow(
                                    api.client.updateFunctionDescription()),
                            LambdaClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    UpdateFunctionDescriptionFlow.UpdateFunctionDescriptionRequest
                                            .class),
                            FunctionDetails.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    LambdaClient.JSON.readTree(LambdaClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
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
                new Thread(serving, "amazon-lambda-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "amazon-lambda-" + UUID.randomUUID();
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
        final LambdaClient client;

        final JsonNode scenario;

        Fixture(String operation) throws Exception {
            String fixture =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../../conformance/connectors/amazon/lambda/scenarios.json");
            scenario =
                    java.util.stream.StreamSupport.stream(
                                    LambdaClient.JSON
                                            .readTree(Paths.get(fixture).toFile())
                                            .required("scenarios")
                                            .spliterator(),
                                    false)
                            .filter(
                                    s -> {
                                        if (!operation.equals(s.path("operation").asText()))
                                            return false;
                                        if (operation.equals("deleteFunction")
                                                && !s.path("name")
                                                        .asText()
                                                        .equals("deleteFunction-deleted"))
                                            return false;
                                        return Arrays.asList(
                                                        "found", "listed", "deleted", "updated")
                                                .contains(s.at("/expected/branch").asText());
                                    })
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            client = LambdaClient.fromProject(exampleProject(origin), "amazon-lambda");
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                String signature = exchange.getRequestHeaders().getFirst("Authorization");
                assertTrue(
                        signature.startsWith("AWS4-HMAC-SHA256 Credential=AKIALAMBDACONNECTOR/"));
                String signedHeaders =
                        exchange.getRequestMethod().equals("PUT")
                                ? "content-length;content-type;host;x-amz-date"
                                : "host;x-amz-date";
                assertTrue(
                        signature.contains(
                                "/eu-west-1/lambda/aws4_request, SignedHeaders="
                                        + signedHeaders
                                        + ", Signature="));
                int attempt = sent.incrementAndGet();
                JsonNode recorded = scenario.required("exchanges").required(0);
                boolean mutation = !recorded.required("method").asText().equals("GET");
                int status =
                        attempt == 1
                                ? 503
                                : attempt == 2 && mutation
                                        ? 403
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
                            LambdaClient.JSON.readTree(exchange.getRequestBody()));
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
                                : LambdaClient.JSON.createObjectNode(),
                        LambdaClient.JSON.valueToTree(params));
                String body =
                        status == 403
                                ? "{\"message\":\"refused\"}"
                                : recorded.path("body").asText("");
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
        Scope scope = new Scope("amazon-lambda-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("access_key_id", "AKIALAMBDACONNECTOR")
                        .put("secret_access_key", "lambda-test-secret");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("amazon-lambda", "amazon-lambda"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "amazon-lambda",
                        "amazon-lambda",
                        "github.com/superdurable/dex-connectors-library/connectors/amazon/lambda/go",
                        "amazon-lambda",
                        json.createObjectNode()
                                .put("endpoint", origin)
                                .put("region", "eu-west-1")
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
