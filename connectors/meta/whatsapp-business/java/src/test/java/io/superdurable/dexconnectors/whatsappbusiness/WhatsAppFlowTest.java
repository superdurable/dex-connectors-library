// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.whatsappbusiness;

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
class WhatsAppFlowTest {

    @TempDir Path directory;

    @Test
    void retryListPhoneNumbers() throws Exception {
        try (Fixture api = new Fixture("listPhoneNumbers-success")) {
            PhoneNumbersPage value =
                    read(
                            new ListPhoneNumbersFlow(api.client.listPhoneNumbers()),
                            WhatsAppClient.JSON.treeToValue(
                                    api.scenario.required("input"), ListPhoneNumbersInput.class),
                            PhoneNumbersPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    WhatsAppClient.JSON.readTree(WhatsAppClient.JSON.writeValueAsBytes(value)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retrySendTextMessage() throws Exception {
        try (Fixture api = new Fixture("sendTextMessage-success")) {
            SentMessage value =
                    read(
                            new SendTextMessageFlow(api.client.sendTextMessage()),
                            WhatsAppClient.JSON.treeToValue(
                                    api.scenario.required("input"), SendTextMessageInput.class),
                            SentMessage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    WhatsAppClient.JSON.readTree(WhatsAppClient.JSON.writeValueAsBytes(value)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retrySendTemplateMessage() throws Exception {
        try (Fixture api = new Fixture("sendTemplateMessage-success")) {
            SentMessage value =
                    read(
                            new SendTemplateMessageFlow(api.client.sendTemplateMessage()),
                            WhatsAppClient.JSON.treeToValue(
                                    api.scenario.required("input"), SendTemplateMessageInput.class),
                            SentMessage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    WhatsAppClient.JSON.readTree(WhatsAppClient.JSON.writeValueAsBytes(value)));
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
                new Thread(serving, "whatsapp-business-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "whatsapp-business-" + UUID.randomUUID();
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
        final WhatsAppClient client;

        final JsonNode scenario;

        Fixture(String operation) throws Exception {
            String fixture =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../../conformance/connectors/meta/whatsapp-business/scenarios.json");
            scenario =
                    java.util.stream.StreamSupport.stream(
                                    WhatsAppClient.JSON
                                            .readTree(Paths.get(fixture).toFile())
                                            .required("scenarios")
                                            .spliterator(),
                                    false)
                            .filter(row -> operation.equals(row.required("name").asText()))
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            client = WhatsAppClient.fromProject(exampleProject(origin), "whatsapp-business");
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                assertEquals(
                        "Bearer test-system-user-token",
                        exchange.getRequestHeaders().getFirst("Authorization"));
                int attempt = sent.incrementAndGet();
                JsonNode recorded = scenario.required("exchanges").required(0);
                int status = attempt == 1 ? 503 : recorded.required("status").asInt();
                assertEquals(recorded.required("method").asText(), exchange.getRequestMethod());
                assertEquals(
                        recorded.required("path").asText(), exchange.getRequestURI().getPath());
                if (recorded.has("requestBody")) {
                    assertNull(exchange.getRequestURI().getRawQuery());
                    assertEquals(
                            recorded.get("requestBody"),
                            WhatsAppClient.JSON.readTree(exchange.getRequestBody()));
                } else
                    assertEquals("after=cursor%2F%2Bvalue", exchange.getRequestURI().getRawQuery());
                String body = recorded.required("body").asText();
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

    static LoadedProject exampleProject(String origin) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("whatsapp-business-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode().put("access_token", "test-system-user-token");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("whatsapp-business", "whatsapp-business"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "whatsapp-business",
                        "whatsapp-business",
                        "github.com/superdurable/dex-connectors-library/connectors/meta/whatsapp-business/go",
                        "whatsapp-business",
                        json.createObjectNode()
                                .put("baseUrl", origin)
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
