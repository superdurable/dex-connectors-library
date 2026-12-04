// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.bilibili;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpServer;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.bilibili.AccountIdentity.GetAuthorizedUserOperation;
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
class AccountIdentityFlowTest {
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
                                        + exchange.getRequestHeaders().getFirst("Access-Token"));
                        nonces.add(exchange.getRequestHeaders().getFirst("x-bili-signature-nonce"));
                        if (!validSignature(exchange.getRequestHeaders())) {
                            exchange.sendResponseHeaders(401, -1);
                            return;
                        }
                        byte[] body =
                                "{\"code\":0,\"data\":{\"openid\":\"user-123\",\"name\":\"\u5c0f\u660e\"}}"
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
            GetAuthorizedUserOperation operation =
                    AccountIdentity.fromProject(exampleProject(endpoint), "bilibili");
            AccountIdentityWorker.AccountIdentityFlow flow =
                    new AccountIdentityWorker.AccountIdentityFlow(operation);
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
                    new Thread(serving, "account-identity-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    String flowId = "java-account-identity-" + UUID.randomUUID();
                    client.startFlow(
                            flow, flowId, new AccountIdentityWorker.AccountIdentityRequest());
                    FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                    assertEquals(
                            FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                    AuthorizedUser page = result.getSingleOutput(AuthorizedUser.class);
                    assertEquals("user-123", page.openID);
                    assertEquals("小明", page.name);
                    String expected = "GET /arcopen/fn/user/account/info token789";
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
                    "x-bili-accesskeyid:client123\n"
                        + "x-bili-content-md5:d41d8cd98f00b204e9800998ecf8427e\n"
                        + "x-bili-signature-method:HMAC-SHA256\n"
                        + "x-bili-signature-nonce:"
                            + headers.getFirst("X-Bili-Signature-Nonce")
                            + "\nx-bili-signature-version:2.0\nx-bili-timestamp:"
                            + headers.getFirst("X-Bili-Timestamp");
            javax.crypto.Mac hmac = javax.crypto.Mac.getInstance("HmacSHA256");
            hmac.init(
                    new javax.crypto.spec.SecretKeySpec(
                            "secret456".getBytes(StandardCharsets.US_ASCII), "HmacSHA256"));
            byte[] expected = hmac.doFinal(canonical.getBytes(StandardCharsets.US_ASCII));
            String hex =
                    String.format(
                            java.util.Locale.ROOT, "%064x", new java.math.BigInteger(1, expected));
            return hex.equals(headers.getFirst("Authorization"));
        } catch (java.security.GeneralSecurityException unavailable) {
            throw new AssertionError(unavailable);
        }
    }

    private static LoadedProject exampleProject(String endpoint) throws java.io.IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("bilibili-profile", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("clientID", "client123")
                        .put("appSecret", "secret456")
                        .put("accessToken", "token789");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("bilibili", "bilibili"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ObjectNode settings =
                json.createObjectNode()
                        .put("baseUrl", endpoint)
                        .put("timeout", 0)
                        .put("maxResponseBytes", 0);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "bilibili",
                        "bilibili",
                        "github.com/superdurable/dex-connectors-library/connectors/bilibili/go",
                        "bilibili",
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
