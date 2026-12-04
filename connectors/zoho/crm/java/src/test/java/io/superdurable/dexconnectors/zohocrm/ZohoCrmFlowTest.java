// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressPolicy;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpClient;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.io.UnsupportedEncodingException;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.function.Function;

@Tag("dex-dev")
class ZohoCrmFlowTest {

    @TempDir Path directory;

    @Test
    void retriesFindRecords() throws Exception {
        verifyExample("findRecords-success", client -> new FindRecordsFlow(client.findRecords()),
                input -> {
                    FindRecordsFlow.Request request = new FindRecordsFlow.Request();
                    request.email = input.requiredAt("/conditions/0/value/text").textValue();
                    request.limit = input.required("limit").intValue();
                    request.offset = input.required("offset").intValue();
                    return request;
                }, FindRecordsOutput.class);
    }

    @Test
    void retriesGetRecord() throws Exception {
        verifyExample("getRecord-success", client -> new GetRecordFlow(client.getRecord()),
                input -> RecordResults.JSON.treeToValue(input, GetRecordFlow.Request.class), ZohoRecord.class);
    }

    @Test
    void retriesListModifiedRecords() throws Exception {
        verifyExample("listModifiedRecords-success", client -> new ListModifiedRecordsFlow(client.listModifiedRecords()),
                input -> RecordResults.JSON.treeToValue(input, ListModifiedRecordsFlow.Request.class),
                ListModifiedRecordsOutput.class);
    }

    @Test
    void retriesListModuleFields() throws Exception {
        verifyExample("listModuleFields-success", client -> new ListModuleFieldsFlow(client.listModuleFields()),
                input -> RecordResults.JSON.treeToValue(input, ListModuleFieldsFlow.Request.class),
                ListModuleFieldsOutput.class);
    }

    @Test
    void retriesUpsertRecord() throws Exception {
        verifyExample("upsertRecord-success", client -> new UpsertRecordFlow(client.upsertRecord()),
                input -> {
                    UpsertRecordFlow.Request request = new UpsertRecordFlow.Request();
                    request.email = input.requiredAt("/fields/Email").textValue();
                    request.lastName = input.requiredAt("/fields/Last_Name").textValue();
                    request.triggers = Collections.singletonList(input.requiredAt("/triggers/0").textValue());
                    return request;
                }, UpsertRecordOutput.class);
    }

    @Test
    void retriesUpdateRecord() throws Exception {
        verifyExample("updateRecord-success", client -> new UpdateRecordFlow(client.updateRecord()),
                input -> {
                    UpdateRecordFlow.Request request = new UpdateRecordFlow.Request();
                    request.recordId = input.required("recordId").textValue();
                    request.stage = input.requiredAt("/fields/Stage").textValue();
                    request.triggers = Collections.singletonList(input.requiredAt("/triggers/0").textValue());
                    return request;
                }, UpdateRecordOutput.class);
    }

    private interface InputDecoder<I> {
        I read(JsonNode input) throws IOException;
    }

    private <I, O> void verifyExample(String scenarioName, Function<ZohoCrmClient, Flow<I>> flow,
            InputDecoder<I> input, Class<O> output) throws Exception {
        try (Fixture api = new Fixture(scenarioName)) {
            O result = read(flow.apply(api.client), input.read(api.scenario.required("input")), output);
            JsonNode expected = api.scenario.requiredAt("/expected/output");
            JsonNode actual = RecordResults.JSON.readTree(RecordResults.JSON.writeValueAsBytes(result));
            assertTrue(expected.equals(ZohoCrmFlowTest::compareJsonValues, actual),
                    () -> "Expected " + expected + " but received " + actual);
            assertEquals(2, api.sent.get());
        }
    }

    private static int compareJsonValues(JsonNode left, JsonNode right) {
        if (left.isNumber() && right.isNumber())
            return left.decimalValue().compareTo(right.decimalValue());
        return left.equals(right) ? 0 : 1;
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
                new Thread(serving, "zoho-crm-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(15));
                String flowId = "zoho-crm-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(15));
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
        final ZohoCrmClient client;

        final JsonNode scenario;

        Fixture(String scenarioName) throws Exception {
            String path = System.getenv().getOrDefault("CONNECTOR_CONFORMANCE_FIXTURE",
                    "../../../../conformance/connectors/zoho/crm/scenarios.json");
            JsonNode recorded = RecordResults.JSON.readTree(Paths.get(path).toFile()).required("scenarios");
            scenario =
                    java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
                            .filter(s -> s.path("name").asText().equals(scenarioName))
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort() + "/crm/v8";
            client = ZohoCrmClient.fromProject(
                    ZohoProjectFixture.project("zoho-us-oauth", "https://www.zohoapis.com"),
                    ZohoExampleOperations.CONNECTION_NAME, origin,
                    new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PRIVATE_NETWORK_HTTP),
                    request -> { throw new AssertionError("Unexpected token exchange"); });
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                JsonNode recorded = scenario.path("exchanges").get(0);
                assertEquals(recorded.path("method").asText(), exchange.getRequestMethod());
                assertEquals("/crm/v8" + recorded.path("path").asText(), exchange.getRequestURI().getRawPath());
                assertEquals(
                        recorded.path("requestHeaders").path("Authorization").get(0).asText(),
                        exchange.getRequestHeaders().getFirst("Authorization"));
                assertEquals("application/json", exchange.getRequestHeaders().getFirst("Accept"));
                if (recorded.has("requestBody")) {
                    assertEquals("application/json", exchange.getRequestHeaders().getFirst("Content-Type"));
                    assertEquals(recorded.required("requestBody"),
                            RecordResults.JSON.readTree(exchange.getRequestBody()));
                }
                StringJoiner query = new StringJoiner("&");
                recorded.path("query")
                        .fields()
                        .forEachRemaining(field -> {
                            try {
                                query.add(
                                        field.getKey()
                                                + "="
                                                + java.net.URLEncoder.encode(
                                                        field.getValue().get(0).asText(), "UTF-8"));
                            } catch (UnsupportedEncodingException impossible) {
                                throw new AssertionError(impossible);
                            }
                        });
                assertEquals(
                        query.length() == 0 ? null : query.toString(),
                        exchange.getRequestURI().getRawQuery());
                int status = sent.incrementAndGet() == 1 ? 503 : 200;
                String body = scenario.path("exchanges").get(0).path("body").asText();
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

}
