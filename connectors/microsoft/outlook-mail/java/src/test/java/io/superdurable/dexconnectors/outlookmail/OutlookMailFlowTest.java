// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import io.superdurable.dex.BlobCache;
import io.superdurable.dex.BlobCacheConfig;
import io.superdurable.dex.Client;
import io.superdurable.dex.ClientOptions;
import io.superdurable.dex.Flow;
import io.superdurable.dex.FlowResult;
import io.superdurable.dex.FlowStatus;
import io.superdurable.dex.Registry;
import io.superdurable.dex.Worker;
import io.superdurable.dex.WorkerOptions;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.projectconfig.Configuration;
import io.superdurable.dexconnectors.sdk.projectconfig.ConfigurationStore;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionConfiguration;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionKey;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionStore;
import io.superdurable.dexconnectors.sdk.projectconfig.CredentialMaterial;
import io.superdurable.dexconnectors.sdk.projectconfig.InMemoryObjectStore;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.projectconfig.ProjectConfigurationLoader;
import io.superdurable.dexconnectors.sdk.projectconfig.Scope;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressPolicy;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpClient;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpHeaders;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpRequest;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.URI;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.Arrays;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

@Tag("dex-dev")
final class OutlookMailFlowTest {
    private static final String NAME = OutlookMailExampleOperations.CONNECTION_NAME;
    private static final ConnectionKey KEY = new ConnectionKey(OutlookMailClient.CONNECTOR_ID, NAME);
    private static final String MAILBOX = "support@example.invalid";
    private static final String INITIAL_TOKEN = "OUTLOOK_CONFORMANCE_TOKEN";
    private static final String ROTATED_TOKEN = "synthetic-rotated-access";

    @TempDir Path directory;

    @Test
    void delegatedSearchRetriesAProvider503() throws Exception {
        try (Fixture graph = new Fixture("searchMessages-searched", false)) {
            SearchMessagesFlow.Request input = MessageResults.JSON.treeToValue(graph.scenario.required("input"),
                    SearchMessagesFlow.Request.class);
            SearchMessagesOutput result = run(new SearchMessagesFlow(graph.client.searchMessages()), input,
                    SearchMessagesOutput.class);
            assertOutput(graph, result, 2, 0);
        }
    }

    @Test
    void appOnlyReadRenewsExpiredCredentialAndListsAttachmentMetadata() throws Exception {
        try (Fixture graph = new Fixture("getMessage-attachments", true)) {
            GetMessageFlow.Request input = MessageResults.JSON.treeToValue(graph.scenario.required("input"),
                    GetMessageFlow.Request.class);
            Message result = run(new GetMessageFlow(graph.client.getMessage()), input, Message.class);
            assertOutput(graph, result, 2, 1);
            assertEquals("receipt.pdf", result.attachments.get(0).name);
        }
    }

    @Test
    void moveReadsBackTheDestinationAfterAnUnconfirmedWrite() throws Exception {
        try (Fixture graph = new Fixture("moveMessage-moved", "moveMessage-alreadyMoved", false)) {
            MoveMessageFlow.Request input = MessageResults.JSON.treeToValue(graph.scenario.required("input"),
                    MoveMessageFlow.Request.class);
            MovedMessage result = run(new MoveMessageFlow(graph.client.moveMessage()), input, MovedMessage.class);
            assertOutput(graph, result, 5, 0);
            assertTrue(result.wasAlreadyMoved);
            assertEquals(1, graph.writes.get());
        }
    }

    @Test
    void flagUpdateReadsBackTheRequestedStateAfterAnUnconfirmedWrite() throws Exception {
        try (Fixture graph = new Fixture("setMessageFlags-updated-python", "setMessageFlags-already-applied-python", false)) {
            SetMessageFlagsFlow.Request input = MessageResults.JSON.treeToValue(graph.scenario.required("input"),
                    SetMessageFlagsFlow.Request.class);
            MessageFlags result = run(new SetMessageFlagsFlow(graph.client.setMessageFlags()), input, MessageFlags.class);
            assertOutput(graph, result, 3, 0);
            assertTrue(result.wasAlreadyApplied);
            assertEquals(1, graph.writes.get());
        }
    }

    @Test
    void newMessageRecoversTheSentCopyAfterLosingTheDispatchResponse() throws Exception {
        try (Fixture graph = new Fixture("sendMessage-dispatched-confirmed", false)) {
            SendMessageFlow.Request input = MessageResults.JSON.treeToValue(graph.scenario.required("input"),
                    SendMessageFlow.Request.class);
            SentMessage result = run(new SendMessageFlow(graph.client.sendMessage()), input, SentMessage.class);
            assertOutput(graph, result, 4, 0);
            assertEquals(1, graph.dispatches.get());
            assertTrue(result.wasAlreadySent);
        }
    }

    @Test
    void replyRecoversTheSentCopyAfterLosingTheDispatchResponse() throws Exception {
        try (Fixture graph = new Fixture("replyToMessage-dispatched-confirmed", false)) {
            ReplyToMessageFlow.Request input = MessageResults.JSON.treeToValue(graph.scenario.required("input"),
                    ReplyToMessageFlow.Request.class);
            SentMessage result = run(new ReplyToMessageFlow(graph.client.replyToMessage()), input, SentMessage.class);
            assertOutput(graph, result, 5, 0);
            assertEquals(1, graph.dispatches.get());
            assertTrue(result.wasAlreadySent);
        }
    }

    private static void assertOutput(Fixture graph, Object output, int sends, int refreshes) throws IOException {
        assertNull(graph.providerFailure.get(), () -> "Local Graph assertion failed: " + graph.providerFailure.get());
        JsonNode expected = graph.retryScenario == null ? graph.scenario : graph.retryScenario;
        JsonNode outputSnapshot = expected.requiredAt("/expected/output");
        if (graph.isDelivery) outputSnapshot = outputSnapshot.deepCopy();
        if (graph.isDelivery) ((ObjectNode) outputSnapshot).put("idempotencyMarker", graph.actualMarker);
        assertEquals(outputSnapshot,
                MessageResults.JSON.readTree(MessageResults.JSON.writeValueAsBytes(output)));
        assertEquals(sends, graph.sent.get());
        assertEquals(refreshes, graph.refreshes.get());
    }

    private <I, O> O run(Flow<I> flow, I input, Class<O> output) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache = BlobCache.open(new BlobCacheConfig(directory.resolve("blobs").toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address))) {
            FutureTask<Void> serving;
            O value;
            try (Worker worker = new Worker(registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
                serving = new FutureTask<>(() -> { worker.start(); return null; });
                new Thread(serving, "outlook-mail-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(15));
                String flowId = "outlook-mail-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(20));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                value = result.getSingleOutput(output);
            }
            serving.get(30, TimeUnit.SECONDS);
            return value;
        }
    }

    private static LoadedProject project(boolean appOnly) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("outlook-mail-fixture", "preview");
        String method = appOnly ? OutlookMailClient.APP_ONLY : OutlookMailClient.DELEGATED;
        ObjectNode credentials = MessageResults.JSON.createObjectNode()
                .put("client_id", "synthetic-client")
                .put("client_secret", "synthetic-secret")
                .put("access_token", INITIAL_TOKEN);
        if (appOnly) credentials.put("tenant_id", "contoso.onmicrosoft.com");
        else credentials.put("refresh_token", "synthetic-refresh");
        new ConnectionStore(objects, scope).replaceCredential(KEY, 0, new CredentialMaterial(
                credentials, Rfc3339NanoTimestamp.fromInstant(Instant.now().plusSeconds(appOnly ? -1 : 3600)), method));
        ObjectNode settings = MessageResults.JSON.createObjectNode();
        if (appOnly) settings.put("mailbox", MAILBOX);
        ConnectionConfiguration entry = new ConnectionConfiguration(OutlookMailClient.CONNECTOR_ID, NAME,
                "github.com/superdurable/dex-connectors-library/connectors/microsoft/outlook-mail/go",
                OutlookMailClient.PROVIDER, settings, method, "");
        ConfigurationStore store = new ConfigurationStore(objects, scope);
        Configuration installed = store.writeConfiguration(0,
                Configuration.newBuilder(scope, 1).addConnection(entry).build()).getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(objects, scope,
                store.freezeConfiguration(installed.getRevision()), null);
    }

    private static final class Fixture implements AutoCloseable {
        final JsonNode scenario;
        final JsonNode retryScenario;
        final OutlookMailClient client;
        final AtomicInteger sent = new AtomicInteger();
        final AtomicInteger writes = new AtomicInteger();
        final AtomicInteger dispatches = new AtomicInteger();
        final AtomicInteger refreshes = new AtomicInteger();
        final AtomicReference<Throwable> providerFailure = new AtomicReference<>();
        private final HttpServer server;
        private final boolean appOnly;
        private final boolean isDelivery;
        private volatile String actualMarker;

        Fixture(String scenarioName, boolean appOnly) throws Exception {
            this(scenarioName, null, appOnly);
        }

        Fixture(String scenarioName, String retryScenarioName, boolean appOnly) throws Exception {
            this.appOnly = appOnly;
            JsonNode scenarios = MessageResults.JSON.readTree(Paths.get(System.getProperty("outlook.conformance.fixture"))
                    .toFile()).required("scenarios");
            scenario = findScenario(scenarios, scenarioName);
            retryScenario = retryScenarioName == null ? null : findScenario(scenarios, retryScenarioName);
            String operation = scenario.required("operation").asText();
            isDelivery = "sendMessage".equals(operation) || "replyToMessage".equals(operation);
            server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            ProviderHttpClient local = new ProviderHttpClient(Duration.ofSeconds(10), AddressPolicy.PRIVATE_NETWORK_HTTP);
            client = OutlookMailClient.fromProject(project(appOnly), NAME, request -> {
                URI target = URI.create(request.getUrl());
                assertEquals("https", target.getScheme());
                assertEquals("graph.microsoft.com", target.getRawAuthority());
                String relative = target.getRawPath() + (target.getRawQuery() == null ? "" : "?" + target.getRawQuery());
                ProviderHttpRequest.Builder redirected = ProviderHttpRequest.newBuilder(request.getMethod(), origin + relative);
                request.getHeaders().forEach(redirected::header);
                if (request.getBody() != null) redirected.body(request.getBody());
                return local.send(redirected.build());
            }, this::refresh, Clock.systemUTC());
            server.createContext("/", this::answer);
            server.start();
        }

        private static JsonNode findScenario(JsonNode scenarios, String name) {
            return java.util.stream.StreamSupport.stream(scenarios.spliterator(), false)
                    .filter(row -> name.equals(row.required("name").asText())).findFirst().get();
        }

        private ProviderHttpResponse refresh(ProviderHttpRequest request) throws IOException {
            assertTrue(appOnly);
            assertEquals(1, refreshes.incrementAndGet());
            assertEquals("https://login.microsoftonline.com/contoso.onmicrosoft.com/oauth2/v2.0/token", request.getUrl());
            assertEquals("POST", request.getMethod());
            Map<String, String> parameters = parameters(new String(request.getBody(), StandardCharsets.UTF_8));
            assertEquals("client_credentials", parameters.get("grant_type"));
            assertEquals("https://graph.microsoft.com/.default", parameters.get("scope"));
            assertEquals("synthetic-client", parameters.get("client_id"));
            assertEquals("synthetic-secret", parameters.get("client_secret"));
            return ProviderHttpResponse.buffered(200, ProviderHttpHeaders.EMPTY,
                    MessageResults.JSON.writeValueAsBytes(MessageResults.JSON.createObjectNode()
                            .put("access_token", ROTATED_TOKEN).put("token_type", "Bearer").put("expires_in", 3600)));
        }

        private void answer(HttpExchange exchange) throws IOException {
            try {
                int attempt = sent.incrementAndGet();
                JsonNode expected = expectedExchange(attempt);
                assertNotNull(expected, "Unexpected Microsoft Graph request");
                String path = expected.required("path").asText();
                if (appOnly) path = "/users/" + MAILBOX + path.substring("/me".length());
                assertEquals(expected.required("method").asText(), exchange.getRequestMethod());
                assertEquals("/v1.0" + path, exchange.getRequestURI().getPath());
                assertEquals("Bearer " + (appOnly ? ROTATED_TOKEN : INITIAL_TOKEN),
                        exchange.getRequestHeaders().getFirst("Authorization"));
                assertEquals("application/json", exchange.getRequestHeaders().getFirst("Accept"));
                String actualPreference = exchange.getRequestHeaders().getFirst("Prefer");
                assertEquals(expected.requiredAt("/requestHeaders/Prefer"), MessageResults.JSON.valueToTree(
                        Arrays.asList(actualPreference.split(", "))));
                Map<String, String> query = parameters(exchange.getRequestURI().getRawQuery());
                assertEquals(expected.path("query").size(), query.size());
                if (isDelivery && attempt == 1) {
                    String filter = query.get("$filter");
                    assertNotNull(filter);
                    java.util.regex.Matcher marker = java.util.regex.Pattern.compile("'(dex-[0-9a-f-]{36})'\\)$").matcher(filter);
                    assertTrue(marker.find(), "Expected a draft marker derived from a Dex Call ID");
                    actualMarker = marker.group(1);
                }
                query.forEach((key, value) -> assertEquals(rebindMarker(expected.path("query").path(key).path(0).asText()), value));
                if (expected.has("requestBody")) {
                    writes.incrementAndGet();
                    assertEquals("application/json", exchange.getRequestHeaders().getFirst("Content-Type"));
                    assertEquals(MessageResults.JSON.readTree(rebindMarker(expected.required("requestBody").toString())),
                            MessageResults.JSON.readTree(exchange.getRequestBody()));
                }
                if (isDelivery && path.endsWith("/send")) {
                    dispatches.incrementAndGet();
                    assertEquals("0", exchange.getRequestHeaders().getFirst("Content-Length"));
                    assertEquals(-1, exchange.getRequestBody().read());
                }
                if ("after-send".equals(expected.path("transportFailure").asText())) return;
                boolean isRetryResponse = retryScenario != null ? attempt == scenario.required("exchanges").size()
                        : !isDelivery && !appOnly && attempt == 1;
                int status = isRetryResponse ? 503 : expected.required("status").asInt();
                String body = status >= 200 && status < 300 ? expected.path("body").asText() : "{}";
                byte[] bytes = body.getBytes(StandardCharsets.UTF_8);
                exchange.sendResponseHeaders(status, bytes.length);
                exchange.getResponseBody().write(bytes);
            } catch (AssertionError mismatch) {
                providerFailure.compareAndSet(null, mismatch);
                exchange.sendResponseHeaders(400, -1);
            } finally {
                exchange.close();
            }
        }

        private String rebindMarker(String value) {
            return !isDelivery ? value : value.replace(scenario.requiredAt("/expected/output/idempotencyMarker").asText(), actualMarker);
        }

        private JsonNode expectedExchange(int attempt) {
            JsonNode first = scenario.required("exchanges");
            if (retryScenario != null) {
                if (attempt <= first.size()) return first.get(attempt - 1);
                return retryScenario.required("exchanges").get(attempt - first.size() - 1);
            }
            return first.get(appOnly || isDelivery ? attempt - 1 : 0);
        }

        private static Map<String, String> parameters(String query) throws IOException {
            Map<String, String> values = new LinkedHashMap<>();
            if (query == null || query.isEmpty()) return values;
            for (String parameter : query.split("&")) {
                String[] pair = parameter.split("=", 2);
                values.put(URLDecoder.decode(pair[0], "UTF-8"), URLDecoder.decode(pair[1], "UTF-8"));
            }
            return values;
        }

        @Override public void close() { server.stop(0); }
    }
}
