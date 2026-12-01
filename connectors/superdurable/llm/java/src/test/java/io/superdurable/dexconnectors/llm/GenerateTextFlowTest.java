// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.sun.net.httpserver.HttpServer;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.textgen.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.time.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;

@Tag("dex-dev")
class GenerateTextFlowTest {
    @TempDir Path directory;

    @Test
    void retriesWithFreshCredentialsAndReturnsGeneration() throws Exception {
        AtomicInteger attempts = new AtomicInteger(), lookups = new AtomicInteger();
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext(
                "/v1/responses",
                exchange -> {
                    int attempt = attempts.incrementAndGet();
                    byte[] reply =
                            "{\"status\":\"completed\",\"model\":\"demo\",\"output\":[{\"type\":\"message\",\"content\":[{\"type\":\"output_text\",\"text\":\"Hello Dex\"}]}]}"
                                    .getBytes(StandardCharsets.UTF_8);
                    boolean current =
                            ("Bearer fixture-" + attempt)
                                    .equals(exchange.getRequestHeaders().getFirst("Authorization"));
                    exchange.sendResponseHeaders(
                            current ? (attempt == 1 ? 503 : 200) : 401, reply.length);
                    try {
                        exchange.getResponseBody().write(reply);
                    } finally {
                        exchange.close();
                    }
                });
        server.start();
        try {
            ObjectMapper json = new ObjectMapper();
            GenerationConnection connection =
                    GenerationConnection.fromConfiguration(
                            json.createObjectNode()
                                    .put("provider", "openai-compatible")
                                    .put("openaiCompatibleApi", "responses")
                                    .put(
                                            "baseUrl",
                                            "http://127.0.0.1:"
                                                    + server.getAddress().getPort()
                                                    + "/v1")
                                    .put("model", "demo"));
            GenerateTextQuery query =
                    new GenerateTextQuery(
                            connection,
                            call -> new SecretString("fixture-" + lookups.incrementAndGet()));
            TextGenerationRequest input =
                    json.readValue(
                            "{\"messages\":[{\"role\":\"user\",\"text\":\"Hello\"}]}",
                            TextGenerationRequest.class);
            TextGenerationResponse output =
                    read(new GenerateTextFlow(query), input, TextGenerationResponse.class);
            assertEquals("Hello Dex", output.text);
            assertEquals("demo", output.servedModel);
            assertEquals(2, attempts.get());
            assertEquals(2, lookups.get());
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
                new Thread(serving, "llm-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "llm-" + UUID.randomUUID();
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
