// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.iflytek;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpServer;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.iflytek.SparkChat.CreateChatCompletionOperation;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.time.Duration;
import java.util.Collections;
import java.util.UUID;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

@Tag("dex-dev")
class SparkChatFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        HttpServer provider = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        provider.createContext(
                "/",
                exchange -> {
                    try {
                        String path = exchange.getRequestURI().getPath();
                        int index = calls.getAndIncrement();
                        JsonNode payload = new ObjectMapper().readTree(exchange.getRequestBody());
                        boolean valid =
                                path.equals("/v1/chat/completions")
                                        && exchange.getRequestMethod().equals("POST")
                                        && "Bearer example-password"
                                                .equals(
                                                        exchange.getRequestHeaders()
                                                                .getFirst("Authorization"))
                                        && payload.equals(
                                                new ObjectMapper()
                                                        .readTree(
                                                                "{\"model\":\"pro-128k\",\"messages\":[{\"role\":\"user\",\"content\":\"你好\"}],\"stream\":false,\"max_tokens\":1024}"));
                        int status = !valid ? 403 : index == 1 ? 503 : 200;
                        String body =
                                index == 0
                                        ? "{\"code\":11202}"
                                        : "{\"code\":0,\"choices\":[{\"message\":{\"role\":\"assistant\",\"content\":\"你好！\"}}],\"usage\":{\"prompt_tokens\":9007199254740993,\"completion_tokens\":3,\"total_tokens\":9223372036854775807}}";
                        byte[] bytes = body.getBytes(StandardCharsets.UTF_8);
                        exchange.sendResponseHeaders(status, bytes.length);
                        exchange.getResponseBody().write(bytes);
                    } finally {
                        exchange.close();
                    }
                });
        provider.start();
        try {
            String endpoint = "http://127.0.0.1:" + provider.getAddress().getPort();
            CreateChatCompletionOperation operation =
                    SparkChat.fromProject(exampleProject(endpoint), "iflytek");
            CreateChatCompletionFlow flow = new CreateChatCompletionFlow(operation);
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
                            new FutureTask<>(
                                    () -> {
                                        worker.start();
                                        return null;
                                    });
                    new Thread(serving, "spark-chat-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    String flowId = "java-spark-chat-" + UUID.randomUUID();
                    CreateChatCompletionFlow.Request request =
                            new CreateChatCompletionFlow.Request();
                    request.prompt = "你好";
                    client.startFlow(flow, flowId, request);
                    FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                    assertEquals(
                            FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                    ChatCompletion answer = result.getSingleOutput(ChatCompletion.class);
                    assertEquals("你好！", answer.content);
                    assertEquals("pro-128k", answer.model);
                    assertEquals(9007199254740993L, answer.promptTokens);
                    assertEquals(3L, answer.completionTokens);
                    assertEquals(Long.MAX_VALUE, answer.totalTokens);
                    assertEquals(3, calls.get());
                }
                serving.get(30, TimeUnit.SECONDS);
            }
        } finally {
            provider.stop(0);
        }
    }

    private static LoadedProject exampleProject(String endpoint) throws java.io.IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("iflytek-users", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("apiPassword", "example-password");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("iflytek", "iflytek"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ObjectNode settings =
                json.createObjectNode()
                        .put("baseUrl", endpoint)
                        .put("model", "pro-128k")
                        .put("maxOutputTokens", 1024)
                        .put("timeout", "14.5s500ms")
                        .put("maxResponseBytes", 0);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "iflytek",
                        "iflytek",
                        "github.com/superdurable/dex-connectors-library/connectors/iflytek/go",
                        "iflytek",
                        settings);
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
