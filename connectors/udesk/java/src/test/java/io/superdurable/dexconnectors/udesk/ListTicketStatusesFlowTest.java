// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.udesk;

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
class ListTicketStatusesFlowTest {

    @TempDir Path directory;

    @Test
    void preservesTheThreeFilterChoices() throws Exception {
        for (String wire :
                new String[] {
                    "{}",
                    "{\"enabledOnly\":null}",
                    "{\"enabledOnly\":true}",
                    "{\"enabledOnly\":false}"
                }) {
            ListTicketStatusesFlow.StatusFilter filter =
                    UdeskClient.JSON.readValue(wire, ListTicketStatusesFlow.StatusFilter.class);
            JsonNode actual =
                    UdeskClient.JSON.valueToTree(
                            new ListTicketStatusesInput(filter.getEnabledOnly()));
            assertEquals(UdeskClient.JSON.readTree(wire.contains("null") ? "{}" : wire), actual);
        }
    }

    @Test
    void retriesAndReturnsListTicketStatuses() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/udesk/scenarios.json");
        JsonNode scenario =
                java.util.stream.StreamSupport.stream(
                                UdeskClient.JSON
                                        .readTree(Paths.get(fixture).toFile())
                                        .required("scenarios")
                                        .spliterator(),
                                false)
                        .filter(s -> s.path("name").asText().equals("listTicketStatuses-listed"))
                        .findFirst()
                        .get();
        java.util.concurrent.atomic.AtomicInteger calls =
                new java.util.concurrent.atomic.AtomicInteger();
        Set<String> nonces = new HashSet<>();
        com.sun.net.httpserver.HttpServer service =
                com.sun.net.httpserver.HttpServer.create(
                        new java.net.InetSocketAddress("127.0.0.1", 0), 0);
        service.createContext(
                "/",
                exchange -> {
                    int index = calls.getAndIncrement();
                    int status = 400;
                    byte[] body = {};
                    try {
                        java.util.Map<String, String> params = new HashMap<>();
                        for (String pair : exchange.getRequestURI().getRawQuery().split("&")) {
                            String[] field = pair.split("=", 2);
                            params.put(field[0], java.net.URLDecoder.decode(field[1], "UTF-8"));
                        }
                        String nonce = params.get("nonce"),
                                time = params.get("timestamp"),
                                email = params.get("email");
                        java.security.MessageDigest sha =
                                java.security.MessageDigest.getInstance("SHA-256");
                        byte[] digest =
                                sha.digest(
                                        (email
                                                        + "&REDACTED_API_TOKEN&"
                                                        + time
                                                        + "&"
                                                        + nonce
                                                        + "&v2")
                                                .getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        if (exchange.getRequestMethod().equals("GET")
                                && exchange.getRequestURI()
                                        .getPath()
                                        .equals("/open_api_v1/tickets/status")
                                && exchange.getRequestHeaders()
                                        .getFirst("Accept")
                                        .equals("application/json")
                                && exchange.getRequestBody().read() == -1
                                && params.size() == 6
                                && "true".equals(params.get("enable"))
                                && "v2".equals(params.get("sign_version"))
                                && "REDACTED_ADMIN@example.invalid".equals(email)
                                && nonce.matches("[0-9a-f]{32}")
                                && Long.parseLong(time) > 0
                                && nonces.add(nonce)
                                && String.format(
                                                Locale.ROOT,
                                                "%064x",
                                                new java.math.BigInteger(1, digest))
                                        .equals(params.get("sign"))) {
                            status = index == 0 ? 503 : 200;
                            body =
                                    scenario.required("exchanges")
                                            .get(0)
                                            .required("body")
                                            .asText()
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8);
                        }
                    } catch (java.security.NoSuchAlgorithmException missing) {
                        throw new AssertionError(missing);
                    }
                    try {
                        exchange.sendResponseHeaders(status, body.length);
                        exchange.getResponseBody().write(body);
                    } finally {
                        exchange.close();
                    }
                });
        service.start();
        try {
            String origin = "http://127.0.0.1:" + service.getAddress().getPort();
            UdeskClient provider = UdeskClient.fromProject(exampleProject(origin), "udesk");
            ListTicketStatusesOutput value =
                    read(
                            new ListTicketStatusesFlow(provider.listTicketStatuses()),
                            UdeskClient.JSON.treeToValue(
                                    scenario.required("input"),
                                    ListTicketStatusesFlow.StatusFilter.class),
                            ListTicketStatusesOutput.class);
            assertEquals(
                    scenario.required("expected").required("output"),
                    UdeskClient.JSON.readTree(UdeskClient.JSON.writeValueAsBytes(value)));
            assertEquals(2, calls.get());
        } finally {
            service.stop(0);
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
                new Thread(serving, "udesk-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "udesk-" + UUID.randomUUID();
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
        Scope scope = new Scope("udesk-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("admin_email", "REDACTED_ADMIN@example.invalid")
                        .put("api_token", "REDACTED_API_TOKEN");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("udesk", "udesk"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "udesk",
                        "udesk",
                        "github.com/superdurable/dex-connectors-library/connectors/udesk/go",
                        "udesk",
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
