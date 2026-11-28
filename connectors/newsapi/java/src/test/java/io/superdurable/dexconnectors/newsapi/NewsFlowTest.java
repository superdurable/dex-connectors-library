// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.newsapi;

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
class NewsFlowTest {

    @TempDir Path directory;

    @Test
    void retrySearchArticles() throws Exception {
        try (Fixture api = new Fixture()) {
            ArticlePage page =
                    read(
                            new SearchArticlesFlow(api.client.searchArticles()),
                            new SearchArticlesFlow.ArticleSearchRequest("space"),
                            ArticlePage.class);
            assertEquals("Morning edition", page.articles.get(0).title);
            assertFalse(page.hasMore);
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetTopHeadlines() throws Exception {
        try (Fixture api = new Fixture()) {
            ArticlePage page =
                    read(
                            new GetTopHeadlinesFlow(api.client.getTopHeadlines()),
                            new GetTopHeadlinesFlow.HeadlineSelectionRequest("us"),
                            ArticlePage.class);
            assertEquals("2026-11-01T00:00:00Z", page.articles.get(0).publishedAt);
            assertTrue(page.hasMore);
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListSources() throws Exception {
        try (Fixture api = new Fixture()) {
            SourcesPage page =
                    read(
                            new ListSourcesFlow(api.client.listSources()),
                            new ListSourcesFlow.PublisherDirectoryRequest("en"),
                            SourcesPage.class);
            assertEquals("paper", page.sources.get(0).id);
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
                new Thread(serving, "newsapi-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "newsapi-" + UUID.randomUUID();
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
        final NewsAPIClient client;

        Fixture() throws Exception {
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort() + "/v2";
            client = NewsAPIClient.fromProject(exampleProject(origin), "newsapi");
            server.createContext("/v2", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                assertEquals("fixture-key", exchange.getRequestHeaders().getFirst("X-Api-Key"));
                int attempt = sent.incrementAndGet();
                int status = attempt == 1 ? 503 : 200;
                String body;
                switch (exchange.getRequestURI().toString()) {
                    case "/v2/everything?q=space":
                        body =
                                "{\"status\":\"ok\",\"totalResults\":21,\"articles\":[{\"source\":{\"id\":\"paper\",\"name\":\"Paper\"},\"title\":\"Morning"
                                    + " edition\",\"publishedAt\":\"2026-11-01T02:00:00+02:00\"}]}";
                        break;
                    case "/v2/top-headlines?country=us":
                        body =
                                "{\"status\":\"ok\",\"totalResults\":21,\"articles\":[{\"source\":{\"id\":\"paper\",\"name\":\"Paper\"},\"title\":\"Morning"
                                    + " edition\",\"publishedAt\":\"2026-11-01T02:00:00+02:00\"}]}";
                        break;
                    case "/v2/top-headlines/sources?language=en":
                        body =
                                "{\"status\":\"ok\",\"sources\":[{\"id\":\"paper\",\"name\":\"Paper\",\"language\":\"en\"}]}";
                        break;
                    default:
                        throw new AssertionError("Unexpected NewsAPI query");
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
        Scope scope = new Scope("newsapi-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("api_key", "fixture-key");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("newsapi", "newsapi"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "newsapi",
                        "newsapi",
                        "github.com/superdurable/dex-connectors-library/connectors/newsapi/go",
                        "newsapi",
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
