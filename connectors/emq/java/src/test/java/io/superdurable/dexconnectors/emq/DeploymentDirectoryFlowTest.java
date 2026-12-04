// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.emq;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpServer;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.emq.DeploymentDirectory.ListDeploymentsOperation;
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
class DeploymentDirectoryFlowTest {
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
                                "[{\"connections\":1000,\"tps\":1000,\"createAt\":\"2024-11-21 02:51\",\"deploymentID\":\"mdfba81f\",\"deploymentName\":\"deployment-mdfba81f\",\"deploymentType\":\"serverless\",\"platform\":\"AWS\",\"projectName\":\"default\",\"region\":\"N. Virginia (us-east-1)\",\"status\":\"stopped\",\"version\":\"v5\",\"private\":\"private-data\"}]"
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
            String endpoint =
                    "http://127.0.0.1:" + provider.getAddress().getPort() + "/public_api/v1";
            ListDeploymentsOperation operation =
                    DeploymentDirectory.fromProject(exampleProject(endpoint), "emq");
            DeploymentDirectoryWorker.DeploymentDirectoryFlow flow =
                    new DeploymentDirectoryWorker.DeploymentDirectoryFlow(operation);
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
                    new Thread(serving, "deployment-list-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    String flowId = "java-deployment-list-" + UUID.randomUUID();
                    client.startFlow(
                            flow,
                            flowId,
                            new DeploymentDirectoryWorker.DeploymentDirectoryRequest());
                    FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                    assertEquals(
                            FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                    ListDeploymentsOutput page =
                            result.getSingleOutput(ListDeploymentsOutput.class);
                    assertEquals(1, page.deployments.size());
                    assertEquals("mdfba81f", page.deployments.get(0).deploymentId);
                    assertEquals(1000L, page.deployments.get(0).connections);
                    assertEquals("stopped", page.deployments.get(0).status);
                    assertEquals(
                            java.util.Arrays.asList(
                                    "GET /public_api/v1/deployments Basic"
                                        + " dGVzdC1wbGF0Zm9ybS1rZXk6dGVzdC1wbGF0Zm9ybS1zZWNyZXQ=",
                                    "GET /public_api/v1/deployments Basic"
                                        + " dGVzdC1wbGF0Zm9ybS1rZXk6dGVzdC1wbGF0Zm9ybS1zZWNyZXQ="),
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
        Scope scope = new Scope("emq-listing", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("platform_api_key", "test-platform-key")
                        .put("platform_api_secret", "test-platform-secret");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("emq", "emq"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ObjectNode settings =
                json.createObjectNode()
                        .put("platformEndpoint", endpoint)
                        .put("timeout", 0)
                        .put("maxResponseBytes", 0);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "emq",
                        "emq",
                        "github.com/superdurable/dex-connectors-library/connectors/emq/go",
                        "emq",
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
