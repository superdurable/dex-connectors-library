// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.heap;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;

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
class HeapFlowTest {

    @TempDir Path directory;

    @Test
    void absoluteUpdatesRepeatIdenticalRequests() throws Exception {
        Map<String, String> properties = Collections.singletonMap("Plan", "Pro");
        try (Fixture api = new Fixture()) {
            assertTrue(
                    read(
                                    new SetUserPropertiesFlow(api.client.setUserProperties()),
                                    new SetUserPropertiesFlow.UserSelection("member-1", properties),
                                    UserPropertiesResult.class)
                            .accepted);
            assertTrue(
                    read(
                                    new SetAccountPropertiesFlow(api.client.setAccountProperties()),
                                    new SetAccountPropertiesFlow.AccountSelection(
                                            "account-1", properties),
                                    AccountPropertiesResult.class)
                            .accepted);
            assertEquals(
                    Arrays.asList(
                            "/api/add_user_properties",
                            "/api/add_user_properties",
                            "/api/add_account_properties",
                            "/api/add_account_properties"),
                    api.paths);
            assertEquals(api.bodies.get(0), api.bodies.get(1));
            assertEquals(api.bodies.get(2), api.bodies.get(3));
            assertEquals("12345", api.bodies.get(0).path("app_id").asText());
            assertEquals("member-1", api.bodies.get(0).path("identity").asText());
            assertEquals("account-1", api.bodies.get(2).path("account_id").asText());
        }
    }

    @Test
    void repeatedEventCallsHaveIndependentKeys() throws Exception {
        try (Fixture api = new Fixture()) {
            TrackEventFlow flow = new TrackEventFlow(api.client.trackEvent());
            TrackEventFlow.EventSelection input =
                    new TrackEventFlow.EventSelection(
                            "member-1", "Upgraded", "", Collections.emptyMap());
            for (int i = 0; i < 2; i++) assertTrue(read(flow, input, EventTracked.class).accepted);
            assertEquals(Collections.nCopies(4, "/api/track"), api.paths);
            assertEquals(api.bodies.get(0), api.bodies.get(1));
            assertEquals(api.bodies.get(2), api.bodies.get(3));
            String first = api.bodies.get(0).required("idempotency_key").asText();
            String second = api.bodies.get(2).required("idempotency_key").asText();
            assertTrue(first.matches("[a-f0-9]{64}"));
            assertTrue(second.matches("[a-f0-9]{64}"));
            assertNotEquals(first, second);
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
                        new FutureTask<>(() -> {
                            worker.start();
                            return null;
                        });
                new Thread(serving, "heap-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "heap-" + UUID.randomUUID();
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
        final List<JsonNode> bodies = Collections.synchronizedList(new ArrayList<>());
        final List<String> paths = Collections.synchronizedList(new ArrayList<>());
        final com.sun.net.httpserver.HttpServer server;
        final HeapClient client;

        Fixture() throws Exception {
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            server.createContext(
                    "/",
                    exchange -> {
                        try {
                            paths.add(exchange.getRequestURI().getPath());
                            bodies.add(new ObjectMapper().readTree(exchange.getRequestBody()));
                            exchange.sendResponseHeaders(bodies.size() % 2 == 1 ? 503 : 200, -1);
                        } finally {
                            exchange.close();
                        }
                    });
            server.start();
            client =
                    HeapClient.fromProject(
                            exampleProject("http://127.0.0.1:" + server.getAddress().getPort()),
                            "heap");
        }

        public void close() {
            server.stop(0);
        }
    }

    static LoadedProject exampleProject(String origin) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("heap-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "heap",
                        "heap",
                        "github.com/superdurable/dex-connectors-library/connectors/heap/go",
                        "heap",
                        json.createObjectNode().put("baseUrl", origin).put("appId", "12345"));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
