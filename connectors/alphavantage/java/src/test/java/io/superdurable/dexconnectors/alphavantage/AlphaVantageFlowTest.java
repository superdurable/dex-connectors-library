// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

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
class AlphaVantageFlowTest {

    @TempDir Path directory;

    @Test
    void retriesGetGlobalQuote() throws Exception {
        replay(
                "getGlobalQuote-found",
                StockInput.class,
                GlobalQuoteOutput.class,
                client -> new GetGlobalQuoteFlow(client.getGlobalQuote()));
    }

    @Test
    void retriesGetTimeSeriesDaily() throws Exception {
        replay(
                "getTimeSeriesDaily-found",
                StockInput.class,
                DailySeriesOutput.class,
                client -> new GetTimeSeriesDailyFlow(client.getTimeSeriesDaily()));
    }

    @Test
    void retriesSearchSymbols() throws Exception {
        replay(
                "searchSymbols-found",
                SymbolSearchInput.class,
                SymbolSearchOutput.class,
                client -> new SearchSymbolsFlow(client.searchSymbols()));
    }

    @Test
    void retriesGetCurrencyExchangeRate() throws Exception {
        replay(
                "getCurrencyExchangeRate-found",
                CurrencyPairInput.class,
                CurrencyExchangeRateOutput.class,
                client -> new GetCurrencyExchangeRateFlow(client.getCurrencyExchangeRate()));
    }

    @Test
    void retriesGetMarketStatus() throws Exception {
        replay(
                "getMarketStatus-found",
                MarketStatusInput.class,
                MarketStatusOutput.class,
                client -> new GetMarketStatusFlow(client.getMarketStatus()));
    }

    @Test
    void retriesGetTopGainersLosers() throws Exception {
        replay(
                "getTopGainersLosers-found",
                MarketMoversInput.class,
                MarketMoversOutput.class,
                client -> new GetTopGainersLosersFlow(client.getTopGainersLosers()));
    }

    private <I, O> void replay(
            String name,
            Class<I> inputType,
            Class<O> outputType,
            java.util.function.Function<AlphaVantageClient, Flow<I>> flow)
            throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/alphavantage/scenarios.json");
        JsonNode scenario =
                java.util.stream.StreamSupport.stream(
                                AlphaVantageClient.JSON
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
                        Map<String, List<String>> params = new TreeMap<>();
                        for (String pair : request.getRequestURI().getRawQuery().split("&")) {
                            String[] parts = pair.split("=", 2);
                            params.computeIfAbsent(
                                            java.net.URLDecoder.decode(parts[0], "UTF-8"),
                                            key -> new ArrayList<>())
                                    .add(java.net.URLDecoder.decode(parts[1], "UTF-8"));
                        }
                        boolean matches =
                                "GET".equals(request.getRequestMethod())
                                        && exchange.required("path")
                                                .asText()
                                                .equals(request.getRequestURI().getPath())
                                        && exchange.required("query")
                                                .equals(AlphaVantageClient.JSON.valueToTree(params))
                                        && request.getRequestBody().read() == -1;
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
                        int status = matches ? 200 : 400;
                        byte[] bytes =
                                (index == 0
                                                ? "{\"Note\":\"rate limit\"}"
                                                : exchange.required("body").asText())
                                        .getBytes(java.nio.charset.StandardCharsets.UTF_8);
                        request.sendResponseHeaders(status, bytes.length);
                        request.getResponseBody().write(bytes);
                    } finally {
                        request.close();
                    }
                });
        server.start();
        try {
            AlphaVantageClient provider =
                    AlphaVantageClient.fromProject(
                            exampleProject("http://127.0.0.1:" + server.getAddress().getPort()),
                            "alphavantage");
            O output =
                    read(
                            flow.apply(provider),
                            AlphaVantageClient.JSON.treeToValue(
                                    scenario.required("input"), inputType),
                            outputType);
            assertEquals(
                    scenario.required("expected").required("output"),
                    AlphaVantageClient.JSON.valueToTree(output));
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
                new Thread(serving, "alphavantage-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "alphavantage-" + UUID.randomUUID();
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
        Scope scope = new Scope("alphavantage-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("api_key", "test-key-123");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("alphavantage", "alphavantage"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "alphavantage",
                        "alphavantage",
                        "github.com/superdurable/dex-connectors-library/connectors/alphavantage/go",
                        "alphavantage",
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
