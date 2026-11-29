// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.agora;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpServer;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.agora.AgentDirectory.ListRunningAgentsOperation;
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
class AgentDirectoryFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        HttpServer provider = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        java.util.Queue<String> paths = new java.util.concurrent.ConcurrentLinkedQueue<>();
        provider.createContext(
                "/",
                exchange -> {
                    try {
                        paths.add(
                                exchange.getRequestMethod()
                                        + " "
                                        + exchange.getRequestURI()
                                        + " "
                                        + exchange.getRequestHeaders().getFirst("Authorization"));
                        byte[] body =
                                "{\"data\":{\"count\":1,\"list\":[{\"start_ts\":1735035893,\"status\":\"RUNNING\",\"agent_id\":\"agent-123\"}]},\"meta\":{\"cursor\":\"next\",\"total\":2},\"status\":\"ok\"}"
                                        .getBytes(StandardCharsets.UTF_8);
                        exchange.sendResponseHeaders(
                                calls.getAndIncrement() == 0 ? 503 : 200, body.length);
                        exchange.getResponseBody().write(body);
                    } finally {
                        exchange.close();
                    }
                });
        provider.start();
        try {
            String endpoint = "http://127.0.0.1:" + provider.getAddress().getPort() + "";
            ListRunningAgentsOperation operation =
                    AgentDirectory.fromProject(exampleProject(endpoint), "agora");
            AgentDirectoryWorker.AgentDirectoryFlow flow =
                    new AgentDirectoryWorker.AgentDirectoryFlow(operation);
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
                    new Thread(serving, "agent-list-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    String flowId = "java-agent-list-" + UUID.randomUUID();
                    client.startFlow(
                            flow, flowId, new AgentDirectoryWorker.AgentDirectoryRequest());
                    FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                    assertEquals(
                            FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                    RunningAgents page = result.getSingleOutput(RunningAgents.class);
                    assertEquals(1, page.count);
                    assertEquals("agent-123", page.agents.get(0).agentId);
                    assertEquals(1735035893L, page.agents.get(0).startTimestamp);
                    assertEquals(2, page.total);
                    assertEquals("next", page.cursor);
                    assertEquals(
                            java.util.Arrays.asList(
                                    "GET /api/conversational-ai-agent/v2/projects/1234567890abcdef1234567890abcdef/agents"
                                        + " Basic Y3VzdG9tZXItaWQ6Y3VzdG9tZXItc2VjcmV0",
                                    "GET /api/conversational-ai-agent/v2/projects/1234567890abcdef1234567890abcdef/agents"
                                        + " Basic Y3VzdG9tZXItaWQ6Y3VzdG9tZXItc2VjcmV0"),
                            new java.util.ArrayList<>(paths));
                    assertEquals(2, calls.get());
                }
                serving.get(30, TimeUnit.SECONDS);
            }
        } finally {
            provider.stop(0);
        }
    }

    private static LoadedProject exampleProject(String endpoint) throws java.io.IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("agora-listing", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("appId", "1234567890abcdef1234567890abcdef")
                        .put("customerId", "customer-id")
                        .put("customerSecret", "customer-secret");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("agora", "agora"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ObjectNode settings =
                json.createObjectNode()
                        .put("baseUrl", endpoint)
                        .put("timeout", 0)
                        .put("maxResponseBytes", 0);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "agora",
                        "agora",
                        "github.com/superdurable/dex-connectors-library/connectors/agora/go",
                        "agora",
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
