// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netease;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpServer;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.netease.UserProfile.GetUserProfileOperation;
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
class UserProfileFlowTest {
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
                                        + exchange.getRequestHeaders().getFirst("AppKey"));
                        nonces.add(exchange.getRequestHeaders().getFirst("Nonce"));
                        if (!validSignature(exchange.getRequestHeaders())) {
                            exchange.sendResponseHeaders(401, -1);
                            return;
                        }
                        byte[] body =
                                "{\"code\":200,\"data\":{\"account_id\":\"明 +%@\",\"name\":\"\u5c0f\u660e\"}}"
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
            GetUserProfileOperation operation =
                    UserProfile.fromProject(exampleProject(endpoint), "netease");
            UserProfileWorker.UserProfileFlow flow =
                    new UserProfileWorker.UserProfileFlow(operation);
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
                    new Thread(serving, "user-profile-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    String flowId = "java-user-profile-" + UUID.randomUUID();
                    client.startFlow(flow, flowId, new UserProfileWorker.ProfileRequest("明 +%@"));
                    FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                    assertEquals(
                            FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                    GetUserProfileOutput page = result.getSingleOutput(GetUserProfileOutput.class);
                    assertEquals("明 +%@", page.accountId);
                    assertEquals("小明", page.name);
                    String expected = "GET /im/v2/users/%E6%98%8E%20+%25@ test-app-key";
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
                    "test-app-secret" + headers.getFirst("Nonce") + headers.getFirst("CurTime");
            byte[] expected =
                    java.security.MessageDigest.getInstance("SHA-1")
                            .digest(canonical.getBytes(StandardCharsets.US_ASCII));
            String hex =
                    String.format(
                            java.util.Locale.ROOT, "%040x", new java.math.BigInteger(1, expected));
            return hex.equals(headers.getFirst("CheckSum"));
        } catch (java.security.GeneralSecurityException unavailable) {
            throw new AssertionError(unavailable);
        }
    }

    private static LoadedProject exampleProject(String endpoint) throws java.io.IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("netease-profile", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("app_key", "test-app-key")
                        .put("app_secret", "test-app-secret");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("netease", "netease"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ObjectNode settings =
                json.createObjectNode()
                        .put("baseUrl", endpoint)
                        .put("timeout", 0)
                        .put("maxResponseBytes", 0);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "netease",
                        "netease",
                        "github.com/superdurable/dex-connectors-library/connectors/netease/go",
                        "netease",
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
