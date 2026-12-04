// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.seventeentrack;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpServer;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.seventeentrack.ShipmentList.ListTrackedShipmentsOperation;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;

@Tag("dex-dev")
class ShipmentListFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        HttpServer provider = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        String baseUrl = "http://127.0.0.1:" + provider.getAddress().getPort();
        ObjectMapper json = new ObjectMapper();
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("shipment-list", "preview");

        ObjectNode credentials = json.createObjectNode().put("api_key", "first-test-key");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("seventeentrack", "seventeentrack"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "seventeentrack",
                        "seventeentrack",
                        "github.com/superdurable/dex-connectors-library/connectors/seventeentrack/go",
                        "seventeentrack",
                        json.createObjectNode()
                                .put("baseUrl", baseUrl)
                                .put("timeout", 0)
                                .put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        LoadedProject project =
                ProjectConfigurationLoader.loadProjectFromObjectStore(
                        objects, scope, configs.freezeConfiguration(written.getRevision()), null);
        List<String> received = Collections.synchronizedList(new ArrayList<>());
        provider.createContext(
                "/track/v2.4/gettracklist",
                exchange -> {
                    long page = json.readTree(exchange.getRequestBody()).path("page_no").asLong();
                    received.add(
                            exchange.getRequestMethod()
                                    + "/"
                                    + page
                                    + "/"
                                    + exchange.getRequestHeaders().getFirst("17token"));
                    if (received.size() == 1) {
                        connections.replaceCredential(
                                new ConnectionKey("seventeentrack", "seventeentrack"),
                                1,
                                new CredentialMaterial(
                                        json.createObjectNode().put("api_key", "rotated-test-key"),
                                        null,
                                        "api_key"));
                        exchange.sendResponseHeaders(503, -1);
                    } else {
                        byte[] body =
                                ("{\"code\":0,\"page\":{\"page_no\":2,\"data_total\":43},\"data\":{\"accepted\":[{\"number\":\"RR123456789CN\",\"carrier\":3011}]}}")
                                        .getBytes(StandardCharsets.UTF_8);
                        exchange.sendResponseHeaders(200, body.length);
                        exchange.getResponseBody().write(body);
                    }
                    exchange.close();
                });
        provider.start();
        try {
            ListTrackedShipmentsOperation operation =
                    ShipmentList.fromProject(project, "seventeentrack");
            ShipmentListWorker.ShipmentListFlow flow =
                    new ShipmentListWorker.ShipmentListFlow(operation);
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
                    new Thread(serving, "shipment-list-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    String flowId = "java-shipment-list-" + UUID.randomUUID();
                    client.startFlow(flow, flowId, new ShipmentListWorker.ShipmentListRequest(2));
                    FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                    assertEquals(
                            FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                    TrackedShipmentPage page = result.getSingleOutput(TrackedShipmentPage.class);
                    assertEquals(43, page.total);
                    assertEquals(2, page.pageNumber);
                    assertEquals("RR123456789CN", page.shipments.get(0).number);
                    assertEquals(
                            java.util.Arrays.asList(
                                    "POST/2/first-test-key", "POST/2/rotated-test-key"),
                            received);
                }
                serving.get(30, TimeUnit.SECONDS);
            }
        } finally {
            provider.stop(0);
        }
    }
}
