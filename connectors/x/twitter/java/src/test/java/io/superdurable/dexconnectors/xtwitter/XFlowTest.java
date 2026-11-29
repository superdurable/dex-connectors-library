// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xtwitter;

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
class XFlowTest {

    @TempDir Path directory;

    @org.junit.jupiter.params.ParameterizedTest
    @org.junit.jupiter.params.provider.ValueSource(booleans = {false, true})
    void retriesGetUser(boolean workerEnvironment) throws Exception {
        try (Fixture api = new Fixture("getUser", workerEnvironment)) {
            UserMetadata page =
                    read(
                            new GetUserFlow(api.client.getUser()),
                            new GetUserFlow.GetUserRequest(
                                    api.scenario.path("input").path("username").asText()),
                            UserMetadata.class);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    new ObjectMapper().readTree(new ObjectMapper().writeValueAsBytes(page)));
            assertEquals(2, api.sent.get());
        }
    }

    @org.junit.jupiter.params.ParameterizedTest
    @org.junit.jupiter.params.provider.ValueSource(booleans = {false, true})
    void retriesGetPost(boolean workerEnvironment) throws Exception {
        try (Fixture api = new Fixture("getPost", workerEnvironment)) {
            PostMetadata page =
                    read(
                            new GetPostFlow(api.client.getPost()),
                            new GetPostFlow.GetPostRequest(
                                    api.scenario.path("input").path("postId").asText()),
                            PostMetadata.class);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    new ObjectMapper().readTree(new ObjectMapper().writeValueAsBytes(page)));
            assertEquals(2, api.sent.get());
        }
    }

    @org.junit.jupiter.params.ParameterizedTest
    @org.junit.jupiter.params.provider.ValueSource(booleans = {false, true})
    void retriesSearchRecentPosts(boolean workerEnvironment) throws Exception {
        try (Fixture api = new Fixture("searchRecentPosts", workerEnvironment)) {
            PostPage page =
                    read(
                            new SearchRecentPostsFlow(api.client.searchRecentPosts()),
                            new SearchRecentPostsFlow.SearchRecentPostsRequest(
                                    api.scenario.path("input").path("query").asText(),
                                    api.scenario.path("input").path("maxResults").asLong(),
                                    api.scenario.path("input").path("nextToken").asText()),
                            PostPage.class);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    new ObjectMapper().readTree(new ObjectMapper().writeValueAsBytes(page)));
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
                new Thread(serving, "x-twitter-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "x-twitter-" + UUID.randomUUID();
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
        final XClient client;

        final JsonNode scenario;

        Fixture(String operation, boolean workerEnvironment) throws Exception {
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../../conformance/connectors/x/twitter/scenarios.json");
            JsonNode recorded =
                    new ObjectMapper().readTree(Paths.get(path).toFile()).path("scenarios");
            scenario =
                    java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
                            .filter(s ->
                                    s.path("name")
                                            .asText()
                                            .equals(
                                                    operation
                                                            + (operation.equals("getPost")
                                                                    ? "-found"
                                                                    : "-success")))
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort() + "/2";
            if (workerEnvironment) {
                Map<String, String> environment = new HashMap<>();
                environment.put("X_ACCESS_TOKEN", "sample-x-access-token");
                environment.put("X_BASE_URL", origin);
                client = XWorker.clientFromEnvironment(environment);
            } else {
                client = XClient.fromProject(exampleProject(origin), "x-twitter");
            }
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                JsonNode recorded = scenario.path("exchanges").get(0);
                assertEquals("GET", exchange.getRequestMethod());
                assertEquals(
                        "/2" + recorded.path("path").asText(),
                        exchange.getRequestURI().getRawPath());
                assertEquals(
                        recorded.path("requestHeaders").path("Authorization").get(0).asText(),
                        exchange.getRequestHeaders().getFirst("Authorization"));
                Map<String, List<String>> query = new LinkedHashMap<>();
                if (exchange.getRequestURI().getRawQuery() != null)
                    for (String pair : exchange.getRequestURI().getRawQuery().split("&")) {
                        String[] parts = pair.split("=", 2);
                        query.computeIfAbsent(
                                        java.net.URLDecoder.decode(parts[0], "UTF-8"),
                                        ignored -> new ArrayList<>())
                                .add(java.net.URLDecoder.decode(parts[1], "UTF-8"));
                    }
                assertEquals(
                        recorded.has("query")
                                ? recorded.get("query")
                                : new ObjectMapper().createObjectNode(),
                        new ObjectMapper().valueToTree(query));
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

    static LoadedProject exampleProject(String origin) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("x-twitter-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode().put("access_token", "sample-x-access-token");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("x-twitter", "x-twitter"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "x-twitter",
                        "x-twitter",
                        "github.com/superdurable/dex-connectors-library/connectors/x/twitter/go",
                        "x-twitter",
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
