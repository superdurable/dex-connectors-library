// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.plaid;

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
class PlaidFlowTest {

    @TempDir Path directory;

    @Test
    void retriesGetAccounts() throws Exception {
        replay(
                "getAccounts-found",
                GetAccountsInput.class,
                AccountsSnapshot.class,
                client -> new GetAccountsFlow(client.getAccounts()));
    }

    @Test
    void retriesGetItem() throws Exception {
        replay(
                "getItem-found",
                GetItemInput.class,
                ItemSummary.class,
                client -> new GetItemFlow(client.getItem()));
    }

    @Test
    void retriesRemoveItem() throws Exception {
        replay(
                "removeItem-alreadyAbsent",
                RemoveItemInput.class,
                ItemRemoval.class,
                client -> new RemoveItemFlow(client.removeItem()));
    }

    private <I, O> void replay(
            String name,
            Class<I> inputType,
            Class<O> outputType,
            java.util.function.Function<PlaidClient, Flow<I>> flow)
            throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/plaid/scenarios.json");
        JsonNode scenario =
                java.util.stream.StreamSupport.stream(
                                PlaidClient.JSON
                                        .readTree(Paths.get(fixture).toFile())
                                        .required("scenarios")
                                        .spliterator(),
                                false)
                        .filter(s -> name.equals(s.path("name").asText()))
                        .findFirst()
                        .get();
        java.util.concurrent.atomic.AtomicInteger calls =
                new java.util.concurrent.atomic.AtomicInteger();
        com.sun.net.httpserver.HttpServer server =
                com.sun.net.httpserver.HttpServer.create(
                        new java.net.InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext(
                "/",
                request -> {
                    try {
                        int index = calls.getAndIncrement();
                        JsonNode exchange = scenario.required("exchanges").required(0);
                        boolean matches =
                                "POST".equals(request.getRequestMethod())
                                        && exchange.required("path")
                                                .asText()
                                                .equals(request.getRequestURI().toString())
                                        && exchange.required("requestBody")
                                                .equals(
                                                        PlaidClient.JSON.readTree(
                                                                request.getRequestBody()));
                        Iterator<Map.Entry<String, JsonNode>> headers =
                                exchange.required("requestHeaders").fields();
                        while (headers.hasNext()) {
                            Map.Entry<String, JsonNode> header = headers.next();
                            matches &=
                                    header.getValue()
                                            .required(0)
                                            .asText()
                                            .equals(
                                                    request.getRequestHeaders()
                                                            .getFirst(header.getKey()));
                        }
                        boolean removal = name.startsWith("removeItem-");
                        int status =
                                index == 0
                                        ? (removal ? 200 : 503)
                                        : exchange.required("status").asInt();
                        String body =
                                removal && index == 0 ? "{}" : exchange.required("body").asText();
                        if (!matches) {
                            status = 403;
                            body =
                                    "{\"error_type\":\"INVALID_REQUEST\",\"error_code\":\"UNEXPECTED_TEST_REQUEST\"}";
                        }
                        byte[] bytes = body.getBytes(java.nio.charset.StandardCharsets.UTF_8);
                        request.sendResponseHeaders(status, bytes.length);
                        request.getResponseBody().write(bytes);
                    } finally {
                        request.close();
                    }
                });
        server.start();
        try {
            PlaidClient provider =
                    PlaidClient.fromProject(
                            exampleProject("http://127.0.0.1:" + server.getAddress().getPort()),
                            "plaid");
            O output =
                    read(
                            flow.apply(provider),
                            PlaidClient.JSON.treeToValue(scenario.required("input"), inputType),
                            outputType);
            assertEquals(
                    scenario.required("expected").required("output"),
                    PlaidClient.JSON.valueToTree(output));
            assertEquals(2, calls.get());
        } finally {
            server.stop(0);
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
                new Thread(serving, "plaid-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "plaid-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                value = result.getSingleOutput(output);
            }
            serving.get(30, TimeUnit.SECONDS);
            return value;
        }
    }

    static LoadedProject exampleProject(String baseUrl) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("plaid-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("client_id", "sample-plaid-client-id")
                        .put("secret", "sample-plaid-secret")
                        .put("access_token", "sample-plaid-access-token");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("plaid", "plaid"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "plaid",
                        "plaid",
                        "github.com/superdurable/dex-connectors-library/connectors/plaid/go",
                        "plaid",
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
