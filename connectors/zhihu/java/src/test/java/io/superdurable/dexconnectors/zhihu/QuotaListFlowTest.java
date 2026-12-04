// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zhihu;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.zhihu.QuotaList.ListQuotasOperation;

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
class QuotaListFlowTest {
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
                        assertEquals("/api/v1/quota", exchange.getRequestURI().toString());
                        assertEquals("GET", exchange.getRequestMethod());
                        assertEquals(
                                "Bearer sample-test-key",
                                exchange.getRequestHeaders().getFirst("Authorization"));
                        org.junit.jupiter.api.Assertions.assertTrue(
                                Long.parseLong(
                                                exchange.getRequestHeaders()
                                                        .getFirst("X-Request-Timestamp"))
                                        > 0);
                        assertEquals(-1, exchange.getRequestBody().read());
                        byte[] body =
                                "{\"Code\":0,\"Data\":[{\"APIID\":\"knowledge\",\"APIName\":\"Knowledge Base\",\"TotalQuota\":9223372036854775807,\"TotalUsed\":12,\"RemainingQuota\":488}],\"unused\":\"private\"}"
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
            ListQuotasOperation operation = QuotaList.fromProject(exampleProject(origin), "zhihu");
            QuotaListWorker.QuotaListFlow flow = new QuotaListWorker.QuotaListFlow(operation);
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
                    new Thread(serving, "quota-list-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    String flowId = "java-quota-list-" + UUID.randomUUID();
                    client.startFlow(flow, flowId, new QuotaListWorker.QuotaListRequest());
                    FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                    assertEquals(
                            FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                    QuotaPage page = result.getSingleOutput(QuotaPage.class);
                    assertEquals(1, page.quotas.size());
                    Quota quota = page.quotas.get(0);
                    assertEquals("knowledge", quota.apiId);
                    assertEquals("Knowledge Base", quota.apiName);
                    assertEquals(Long.MAX_VALUE, quota.totalQuota);
                    assertEquals(12L, quota.totalUsed);
                    assertEquals(488L, quota.remainingQuota);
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
        Scope scope = new Scope("zhihu-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("access_secret", "sample-test-key");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("zhihu", "zhihu"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "zhihu",
                        "zhihu",
                        "github.com/superdurable/dex-connectors-library/connectors/zhihu/go",
                        "zhihu",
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
