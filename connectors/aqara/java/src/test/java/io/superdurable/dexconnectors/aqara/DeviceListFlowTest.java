// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.aqara;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpServer;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.aqara.DeviceList.ListDevicesOperation;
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
class DeviceListFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        HttpServer provider = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        java.util.Queue<String> paths = new java.util.concurrent.ConcurrentLinkedQueue<>();
        java.util.Set<String> nonces = java.util.concurrent.ConcurrentHashMap.newKeySet();
        provider.createContext(
                "/",
                exchange -> {
                    try {
                        paths.add(
                                exchange.getRequestMethod()
                                        + " "
                                        + exchange.getRequestURI()
                                        + " "
                                        + exchange.getRequestHeaders().getFirst("Appid"));
                        nonces.add(exchange.getRequestHeaders().getFirst("Nonce"));
                        if (!validSignature(exchange.getRequestHeaders())) {
                            exchange.sendResponseHeaders(401, -1);
                            return;
                        }
                        byte[] body =
                                "{\"code\":0,\"result\":{\"totalCount\":9223372036854775807,\"data\":[{\"did\":\"lumi.1\",\"model\":\"gateway\",\"state\":1,\"modelType\":9007199254740993}]}}"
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
            String endpoint = "http://127.0.0.1:" + provider.getAddress().getPort();
            ListDevicesOperation operation =
                    DeviceList.fromProject(exampleProject(endpoint), "aqara");
            ListDevicesFlow flow = new ListDevicesFlow(operation);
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
                    new Thread(serving, "device-list-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    String flowId = "java-device-list-" + UUID.randomUUID();
                    ListDevicesFlow.Request request = new ListDevicesFlow.Request();
                    request.pageNum = 2;
                    request.pageSize = 25;
                    client.startFlow(flow, flowId, request);
                    FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                    assertEquals(
                            FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                    DevicePage page = result.getSingleOutput(DevicePage.class);
                    assertEquals(Long.MAX_VALUE, page.totalCount);
                    assertEquals(9007199254740993L, page.devices.get(0).modelType);
                    assertEquals(true, page.devices.get(0).online);
                    String expected = "POST /v3.0/open/api test-id";
                    assertEquals(
                            java.util.Arrays.asList(expected, expected),
                            new java.util.ArrayList<>(paths));
                    assertEquals(2, nonces.size());
                    org.junit.jupiter.api.Assertions.assertTrue(
                            nonces.stream().allMatch(value -> value.matches("[0-9a-f]{32}")));
                    assertEquals(2, calls.get());
                }
                serving.get(30, TimeUnit.SECONDS);
            }
        } finally {
            provider.stop(0);
        }
    }

    private static boolean validSignature(com.sun.net.httpserver.Headers headers) {
        try {
            String canonical =
                    ("Accesstoken=test-token&Appid=test-id&Keyid=test-key-id&Nonce="
                                    + headers.getFirst("Nonce")
                                    + "&Time="
                                    + headers.getFirst("Time")
                                    + "TEST-KEY")
                            .toLowerCase(java.util.Locale.ROOT);
            byte[] expected =
                    java.security.MessageDigest.getInstance("MD5")
                            .digest(canonical.getBytes(StandardCharsets.US_ASCII));
            String hex =
                    String.format(
                            java.util.Locale.ROOT, "%032x", new java.math.BigInteger(1, expected));
            return hex.equals(headers.getFirst("Sign"));
        } catch (java.security.GeneralSecurityException unavailable) {
            throw new AssertionError(unavailable);
        }
    }

    private static LoadedProject exampleProject(String endpoint) throws java.io.IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("aqara-devices", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("app_id", "test-id")
                        .put("key_id", "test-key-id")
                        .put("app_key", "TEST-KEY")
                        .put("access_token", "test-token");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("aqara", "aqara"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ObjectNode settings =
                json.createObjectNode()
                        .put("baseUrl", endpoint)
                        .put("timeout", "14.5s500ms")
                        .put("maxResponseBytes", 0);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "aqara",
                        "aqara",
                        "github.com/superdurable/dex-connectors-library/connectors/aqara/go",
                        "aqara",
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
