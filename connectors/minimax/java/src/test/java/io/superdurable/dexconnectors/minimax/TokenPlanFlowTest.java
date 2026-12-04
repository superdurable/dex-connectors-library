// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.minimax;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.minimax.TokenPlan.GetTokenPlanRemainsOperation;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.time.Duration;
import java.util.Collections;
import java.util.UUID;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

@Tag("dex-dev")
class TokenPlanFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        com.sun.net.httpserver.HttpServer server =
                com.sun.net.httpserver.HttpServer.create(
                        new java.net.InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext(
                "/",
                exchange -> {
                    try {
                        assertEquals("/v1/token_plan/remains", exchange.getRequestURI().toString());
                        assertEquals("GET", exchange.getRequestMethod());
                        assertEquals(
                                "Bearer sample-test-key",
                                exchange.getRequestHeaders().getFirst("Authorization"));
                        assertEquals(-1, exchange.getRequestBody().read());
                        byte[] body =
                                "{\"base_resp\":{\"status_code\":0},\"model_remains\":[{\"model_name\":\"Text\",\"current_interval_remaining_percent\":12.5,\"end_time\":9223372036854775807,\"current_weekly_status\":0},{\"model_name\":\"Audio\"}]}"
                                        .getBytes(StandardCharsets.UTF_8);
                        exchange.sendResponseHeaders(
                                calls.incrementAndGet() == 1 ? 503 : 200, body.length);
                        exchange.getResponseBody().write(body);
                    } finally {
                        exchange.close();
                    }
                });
        server.start();
        try {
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            GetTokenPlanRemainsOperation operation =
                    TokenPlan.fromProject(exampleProject(origin), "minimax");
            TokenPlanWorker.TokenPlanFlow flow = new TokenPlanWorker.TokenPlanFlow(operation);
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
                    new Thread(serving, "token-plan-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    String flowId = "java-token-plan-" + UUID.randomUUID();
                    client.startFlow(flow, flowId, new TokenPlanWorker.TokenPlanRequest());
                    FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                    assertEquals(
                            FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                    GetTokenPlanRemainsOutput page =
                            result.getSingleOutput(GetTokenPlanRemainsOutput.class);
                    assertEquals(2, page.modelGroups.size());
                    TokenPlanModelGroup group = page.modelGroups.get(0);
                    assertEquals("Text", group.modelName);
                    assertEquals(Long.MAX_VALUE, group.intervalResetAtMillis);
                    assertEquals(Double.valueOf(12.5), group.intervalRemainingPercent);
                    assertEquals(Long.valueOf(0), group.weeklyStatus);
                    org.junit.jupiter.api.Assertions.assertNull(
                            page.modelGroups.get(1).intervalRemainingPercent);
                    assertEquals(2, calls.get());
                }
                serving.get(30, TimeUnit.SECONDS);
            }
        } finally {
            server.stop(0);
        }
    }

    static LoadedProject exampleProject(String origin) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("minimax-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("api_key", "sample-test-key");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("minimax", "minimax"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "minimax",
                        "minimax",
                        "github.com/superdurable/dex-connectors-library/connectors/minimax/go",
                        "minimax",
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
