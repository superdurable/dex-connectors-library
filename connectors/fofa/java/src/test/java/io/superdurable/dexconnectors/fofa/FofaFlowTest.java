// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fofa;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import com.fasterxml.jackson.databind.JsonNode;
import com.sun.net.httpserver.HttpServer;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.AddressPolicy;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpClient;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpRequest;
import java.net.InetSocketAddress;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.Duration;
import java.util.Collections;
import java.util.UUID;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.stream.StreamSupport;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

@Tag("dex-dev")
class FofaFlowTest {
    @TempDir Path directory;

    @Test
    void retriesAfterAProviderServiceUnavailableResponse() throws Exception {
        String fixture = System.getenv().getOrDefault("CONNECTOR_CONFORMANCE_FIXTURE",
                "../../../conformance/connectors/fofa/scenarios.json");
        JsonNode scenarios = FofaClient.JSON.readTree(Paths.get(fixture).toFile()).required("scenarios");
        JsonNode scenario = StreamSupport.stream(scenarios.spliterator(), false)
                .filter(row -> "searchDomainAssets-found".equals(row.required("name").asText()))
                .findFirst().get();
        JsonNode exchange = scenario.required("exchanges").get(0);
        byte[] response = exchange.required("body").asText().getBytes(StandardCharsets.UTF_8);
        AtomicInteger sends = new AtomicInteger();
        HttpServer provider = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        provider.createContext(exchange.required("path").asText(), request -> {
            try {
                assertEquals("GET", request.getRequestMethod());
                assertEquals("application/json", request.getRequestHeaders().getFirst("Accept"));
                assertNull(request.getRequestHeaders().getFirst("Authorization"));
                int status = sends.incrementAndGet() == 1 ? 503 : 200;
                request.sendResponseHeaders(status, response.length);
                request.getResponseBody().write(response);
            } finally {
                request.close();
            }
        });
        provider.start();
        try {
            String origin = "http://127.0.0.1:" + provider.getAddress().getPort();
            ProviderHttpClient loopback = new ProviderHttpClient(Duration.ofSeconds(15), AddressPolicy.LOOPBACK_ONLY);
            FofaClient fofa = new FofaClient(call -> new SecretString("test-secret"), 0, request -> {
                URI uri = URI.create(request.getUrl());
                assertEquals("https://fofa.info", uri.getScheme() + "://" + uri.getAuthority());
                ProviderHttpRequest.Builder local = ProviderHttpRequest.newBuilder(request.getMethod(),
                        origin + uri.getRawPath() + "?" + uri.getRawQuery()).timeout(request.getTimeout());
                request.getHeaders().forEach(local::header);
                return loopback.send(local.build());
            });
            SearchDomainAssetsFlow.Lookup input =
                    FofaClient.JSON.treeToValue(scenario.required("input"), SearchDomainAssetsFlow.Lookup.class);
            SearchDomainAssetsOutput output = read(
                    new SearchDomainAssetsFlow(fofa.searchDomainAssets()), input, SearchDomainAssetsOutput.class);
            JsonNode actual = FofaClient.JSON.readTree(FofaClient.JSON.writeValueAsBytes(output));
            assertEquals(scenario.required("expected").required("output"), actual);
            assertEquals(2, sends.get());
        } finally {
            provider.stop(0);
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
                new Thread(serving, "fofa-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "fofa-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                value = result.getSingleOutput(output);
            }
            serving.get(30, TimeUnit.SECONDS);
            return value;
        }
    }

}
