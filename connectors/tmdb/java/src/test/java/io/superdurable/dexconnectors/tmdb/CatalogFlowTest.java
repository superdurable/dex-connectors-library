// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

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

@Tag("dex-dev")
class CatalogFlowTest {

    @TempDir Path directory;

    @Test
    void retriesSearchMovies() throws Exception {
        try (Fixture api = new Fixture("searchMovies")) {
            MoviePage result =
                    read(
                            new SearchMoviesFlow(api.client.searchMovies()),
                            new ObjectMapper()
                                    .treeToValue(
                                            api.scenario.required("input"),
                                            SearchMoviesFlow.SearchMoviesRequest.class),
                            MoviePage.class);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    new ObjectMapper().readTree(new ObjectMapper().writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retriesGetMovie() throws Exception {
        try (Fixture api = new Fixture("getMovie")) {
            Movie result =
                    read(
                            new GetMovieFlow(api.client.getMovie()),
                            new ObjectMapper()
                                    .treeToValue(
                                            api.scenario.required("input"),
                                            GetMovieFlow.GetMovieRequest.class),
                            Movie.class);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    new ObjectMapper().readTree(new ObjectMapper().writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retriesSearchTV() throws Exception {
        try (Fixture api = new Fixture("searchTV")) {
            TVPage result =
                    read(
                            new SearchTVFlow(api.client.searchTV()),
                            new ObjectMapper()
                                    .treeToValue(
                                            api.scenario.required("input"),
                                            SearchTVFlow.SearchTVRequest.class),
                            TVPage.class);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    new ObjectMapper().readTree(new ObjectMapper().writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retriesGetTV() throws Exception {
        try (Fixture api = new Fixture("getTV")) {
            TVSeries result =
                    read(
                            new GetTVFlow(api.client.getTV()),
                            new ObjectMapper()
                                    .treeToValue(
                                            api.scenario.required("input"),
                                            GetTVFlow.GetTVRequest.class),
                            TVSeries.class);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    new ObjectMapper().readTree(new ObjectMapper().writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retriesSearchPeople() throws Exception {
        try (Fixture api = new Fixture("searchPeople")) {
            PeoplePage result =
                    read(
                            new SearchPeopleFlow(api.client.searchPeople()),
                            new ObjectMapper()
                                    .treeToValue(
                                            api.scenario.required("input"),
                                            SearchPeopleFlow.SearchPeopleRequest.class),
                            PeoplePage.class);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    new ObjectMapper().readTree(new ObjectMapper().writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retriesGetPerson() throws Exception {
        try (Fixture api = new Fixture("getPerson")) {
            Person result =
                    read(
                            new GetPersonFlow(api.client.getPerson()),
                            new ObjectMapper()
                                    .treeToValue(
                                            api.scenario.required("input"),
                                            GetPersonFlow.GetPersonRequest.class),
                            Person.class);
            assertEquals(
                    api.scenario.path("expected").path("output"),
                    new ObjectMapper().readTree(new ObjectMapper().writeValueAsBytes(result)));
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
                new Thread(serving, "tmdb-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "tmdb-" + UUID.randomUUID();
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
        final TMDBClient client;

        final JsonNode scenario;

        Fixture(String operation) throws Exception {
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/tmdb/scenarios.json");
            JsonNode recorded =
                    new ObjectMapper().readTree(Paths.get(path).toFile()).path("scenarios");
            scenario =
                    java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
                            .filter(s -> s.path("name").asText().equals(operation + "-success"))
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            client = TMDBClient.fromProject(exampleProject(origin + "/3"), "tmdb");
            server.createContext("/", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                JsonNode recorded = scenario.path("exchanges").get(0);
                assertEquals("GET", exchange.getRequestMethod());
                assertEquals(recorded.path("path").asText(), exchange.getRequestURI().getRawPath());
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

    static LoadedProject exampleProject(String baseUrl) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("tmdb-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("api_key", "test-secret-token");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("tmdb", "tmdb"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "tmdb",
                        "tmdb",
                        "github.com/superdurable/dex-connectors-library/connectors/tmdb/go",
                        "tmdb",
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
