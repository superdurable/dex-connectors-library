// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.showapi;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.showapi.WeatherAreaLookup.LookupAreaCodesOperation;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.Path;
import java.time.Duration;
import java.util.Collections;
import java.util.UUID;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

@Tag("dex-dev")
class WeatherAreaLookupFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        com.sun.net.httpserver.HttpServer server =
                com.sun.net.httpserver.HttpServer.create(
                        new java.net.InetSocketAddress("127.0.0.1", 0), 0);
        java.util.concurrent.atomic.AtomicReference<Throwable> providerFailure =
                new java.util.concurrent.atomic.AtomicReference<>();
        server.createContext(
                "/",
                exchange -> {
                    try {
                        assertEquals("POST", exchange.getRequestMethod());
                        assertEquals(
                                "/fixture/9-3?appKey=test-key",
                                exchange.getRequestURI().toASCIIString());
                        assertEquals(
                                "application/x-www-form-urlencoded",
                                exchange.getRequestHeaders().getFirst("Content-Type"));
                        try (java.util.Scanner scanner =
                                new java.util.Scanner(exchange.getRequestBody(), "US-ASCII")) {
                            assertEquals(
                                    "area=%E4%B8%BD%E6%B1%9F", scanner.useDelimiter("\\A").next());
                        }
                        byte[] body =
                                "{\"showapi_res_code\":0,\"showapi_res_body\":{\"ret_code\":0,\"list\":[{\"prov\":\"云南\",\"area\":\"丽江\",\"areaCode\":\"530700\"}]}}"
                                        .getBytes(java.nio.charset.StandardCharsets.UTF_8);
                        exchange.sendResponseHeaders(
                                calls.getAndIncrement() == 0 ? 503 : 200, body.length);
                        exchange.getResponseBody().write(body);
                    } catch (Throwable error) {
                        providerFailure.compareAndSet(null, error);
                        exchange.sendResponseHeaders(400, -1);
                    } finally {
                        exchange.close();
                    }
                });
        server.start();
        try {
            LookupAreaCodesOperation operation =
                    WeatherAreaLookup.fromProject(
                            exampleProject(
                                    "http://127.0.0.1:"
                                            + server.getAddress().getPort()
                                            + "/fixture/"),
                            "showapi");
            WeatherAreaLookupWorker.WeatherAreaLookupFlow flow =
                    new WeatherAreaLookupWorker.WeatherAreaLookupFlow(operation);
            Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
            try (BlobCache cache =
                            BlobCache.open(new BlobCacheConfig(directory.toString(), 16L << 20));
                    Client client = new Client(registry, cache, new ClientOptions(address))) {
                FutureTask<Void> serving;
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
                    new Thread(serving, "weather-area-lookup-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    String flowId = "java-weather-area-lookup-" + UUID.randomUUID();
                    client.startFlow(
                            flow, flowId, new WeatherAreaLookup.LookupAreaCodesInput(" 丽江 "));
                    FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                    if (providerFailure.get() != null)
                        throw new AssertionError(providerFailure.get());
                    assertEquals(
                            FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                    AreaCodeMatches page = result.getSingleOutput(AreaCodeMatches.class);
                    assertEquals("530700", page.matches.get(0).areaCode);
                    assertEquals("云南", page.matches.get(0).province);
                    assertEquals(2, calls.get());
                }
                serving.get(30, TimeUnit.SECONDS);
            }
        } finally {
            server.stop(0);
        }
    }

    static LoadedProject exampleProject(String baseUrl) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("showapi-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("app_key", "test-key");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("showapi", "showapi"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "showapi",
                        "showapi",
                        "github.com/superdurable/dex-connectors-library/connectors/showapi/go",
                        "showapi",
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
