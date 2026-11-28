// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.klaviyo;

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
class ProfilesFlowTest {

    @TempDir Path directory;

    @Test
    void retryLookup() throws Exception {
        try (Fixture api = new Fixture()) {
            Profile result =
                    read(
                            new GetProfileFlow(api.client.getProfile()),
                            new GetProfileFlow.ProfileLookupRequest("sample"),
                            Profile.class);
            assertEquals("sample", result.id);
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryDirectory() throws Exception {
        try (Fixture api = new Fixture()) {
            ProfilesPage result =
                    read(
                            new ListProfilesFlow(api.client.listProfiles()),
                            new ListProfilesFlow.ProfilePageRequest(2, "", ""),
                            ProfilesPage.class);
            assertEquals("sample", result.profiles.get(0).id);
            assertEquals("second+/=", result.nextCursor);
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryEventWithStableId() throws Exception {
        try (Fixture api = new Fixture()) {
            EventAcceptance result =
                    read(
                            new CreateEventFlow(api.client.createEvent()),
                            new CreateEventFlow.ProfileEventRequest(
                                    "reader@example.invalid", "Welcome", null),
                            EventAcceptance.class);
            assertTrue(result.accepted);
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
                        new FutureTask<>(() -> {
                            worker.start();
                            return null;
                        });
                new Thread(serving, "klaviyo-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "klaviyo-" + UUID.randomUUID();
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
        final KlaviyoClient client;
        String uniqueId;

        Fixture() throws Exception {
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort() + "/api";
            client = KlaviyoClient.fromProject(exampleProject(origin), "klaviyo");
            server.createContext("/api", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                assertEquals(
                        "Klaviyo-API-Key pk_native_fixture",
                        exchange.getRequestHeaders().getFirst("Authorization"));
                int attempt = sent.incrementAndGet();
                int status = attempt == 1 ? 503 : 200;
                String body;
                switch (exchange.getRequestURI().getPath()) {
                    case "/api/profiles/sample":
                        body = "{\"data\":{\"type\":\"profile\",\"id\":\"sample\"}}";
                        break;
                    case "/api/profiles":
                        assertEquals(
                                "fields%5Bprofile%5D=email&page%5Bsize%5D=2",
                                exchange.getRequestURI().getRawQuery());
                        body =
                                "{\"data\":[{\"type\":\"profile\",\"id\":\"sample\"}],\"links\":{\"next\":\"https://other.invalid/profiles?page%5Bcursor%5D=second%2B%2F%3D\"}}";
                        break;
                    case "/api/events":
                        String key =
                                new ObjectMapper()
                                        .readTree(exchange.getRequestBody())
                                        .at("/data/attributes/unique_id")
                                        .asText();
                        assertTrue(key.matches("[0-9a-f]{64}"));
                        if (attempt == 1) uniqueId = key;
                        else assertEquals(uniqueId, key);
                        status = attempt == 1 ? 201 : 202;
                        body = "";
                        break;
                    default:
                        throw new AssertionError("Unexpected provider request");
                }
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
        Scope scope = new Scope("klaviyo-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode().put("private_api_key", "pk_native_fixture");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("klaviyo", "klaviyo"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "klaviyo",
                        "klaviyo",
                        "github.com/superdurable/dex-connectors-library/connectors/klaviyo/go",
                        "klaviyo",
                        json.createObjectNode().put("baseUrl", origin));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
