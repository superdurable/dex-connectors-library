// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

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
class ChargebeeFlowTest {

    @TempDir Path directory;

    @Test
    void retriesGetSubscription() throws Exception {
        verifyExample(
                "getSubscription",
                client -> new GetSubscriptionFlow(client.getSubscription()),
                GetSubscriptionInput.class,
                SubscriptionStatus.class);
    }

    @Test
    void retriesListSubscriptions() throws Exception {
        verifyExample(
                "listSubscriptions",
                client -> new ListSubscriptionsFlow(client.listSubscriptions()),
                ListSubscriptionsInput.class,
                SubscriptionPage.class);
    }

    @Test
    void retriesGetCustomer() throws Exception {
        verifyExample(
                "getCustomer",
                client -> new GetCustomerFlow(client.getCustomer()),
                GetCustomerInput.class,
                CustomerIdentity.class);
    }

    @Test
    void retriesListCustomers() throws Exception {
        verifyExample(
                "listCustomers",
                client -> new ListCustomersFlow(client.listCustomers()),
                ListCustomersInput.class,
                CustomerPage.class);
    }

    @Test
    void retriesGetInvoice() throws Exception {
        verifyExample(
                "getInvoice",
                client -> new GetInvoiceFlow(client.getInvoice()),
                GetInvoiceInput.class,
                InvoiceStatus.class);
    }

    @Test
    void retriesListInvoices() throws Exception {
        verifyExample(
                "listInvoices",
                client -> new ListInvoicesFlow(client.listInvoices()),
                ListInvoicesInput.class,
                InvoicePage.class);
    }

    @Test
    void retriesGetEvent() throws Exception {
        verifyExample(
                "getEvent",
                client -> new GetEventFlow(client.getEvent()),
                GetEventInput.class,
                EventSummary.class);
    }

    @Test
    void retriesListEvents() throws Exception {
        verifyExample(
                "listEvents",
                client -> new ListEventsFlow(client.listEvents()),
                ListEventsInput.class,
                EventPage.class);
    }

    private <I, O> void verifyExample(
            String operation,
            Function<ChargebeeClient, Flow<I>> flow,
            Class<I> input,
            Class<O> output)
            throws Exception {
        try (Fixture api = new Fixture(operation)) {
            O result =
                    read(
                            flow.apply(api.client),
                            ChargebeeClient.JSON.treeToValue(api.scenario.required("input"), input),
                            output);
            JsonNode expected = api.scenario.path("expected").path("output");
            JsonNode actual =
                    ChargebeeClient.JSON.readTree(ChargebeeClient.JSON.writeValueAsBytes(result));
            assertTrue(
                    expected.equals(ChargebeeFlowTest::compareJsonValues, actual),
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
                new Thread(serving, "chargebee-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(15));
                String flowId = "chargebee-" + UUID.randomUUID();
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
        final ChargebeeClient client;

        final JsonNode scenario;

        Fixture(String operation) throws Exception {
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/chargebee/scenarios.json");
            JsonNode recorded =
                    ChargebeeClient.JSON.readTree(Paths.get(path).toFile()).path("scenarios");
            String scenarioName;
            switch (operation) {
                case "getSubscription":
                    scenarioName = "getSubscription-found";
                    break;
                case "listSubscriptions":
                    scenarioName = "listSubscriptions-opaque-offset";
                    break;
                case "getCustomer":
                    scenarioName = "getCustomer-optional-email";
                    break;
                case "listCustomers":
                    scenarioName = "listCustomers-opaque-offset";
                    break;
                case "getInvoice":
                    scenarioName = "getInvoice-exact-int64";
                    break;
                case "listInvoices":
                    scenarioName = "listInvoices-exact-int64";
                    break;
                case "getEvent":
                    scenarioName = "getEvent-exact-int64";
                    break;
                case "listEvents":
                    scenarioName = "listEvents-exact-int64";
                    break;
                default:
                    throw new AssertionError(operation);
            }
            scenario =
                    java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
                            .filter(s -> s.path("name").asText().equals(scenarioName))
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            client = ChargebeeClient.fromProject(exampleProject(origin + "/api/v2"), "chargebee");
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                JsonNode recorded = scenario.path("exchanges").get(0);
                assertEquals("GET", exchange.getRequestMethod());
                assertEquals("application/json", exchange.getRequestHeaders().getFirst("Accept"));
                assertEquals(
                        "/api/v2" + recorded.path("path").asText(),
                        exchange.getRequestURI().getRawPath());
                assertEquals(
                        recorded.path("requestHeaders").path("Authorization").get(0).asText(),
                        exchange.getRequestHeaders().getFirst("Authorization"));
                StringJoiner query = new StringJoiner("&");
                recorded.path("query")
                        .fields()
                        .forEachRemaining(field -> {
                            try {
                                query.add(
                                        field.getKey()
                                                + "="
                                                + java.net.URLEncoder.encode(
                                                                field.getValue().get(0).asText(),
                                                                "UTF-8")
                                                        .replace("*", "%2A")
                                                        .replace("%7E", "~"));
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

    static LoadedProject exampleProject(String baseUrl) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("chargebee-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode().put("api_key", "sample-chargebee-api-token");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("chargebee", "chargebee"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "chargebee",
                        "chargebee",
                        "github.com/superdurable/dex-connectors-library/connectors/chargebee/go",
                        "chargebee",
                        json.createObjectNode()
                                .put("baseUrl", baseUrl)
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
