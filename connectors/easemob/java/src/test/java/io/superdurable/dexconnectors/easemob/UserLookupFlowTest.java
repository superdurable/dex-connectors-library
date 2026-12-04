// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.easemob;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpServer;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.easemob.UserLookup.GetUserDetailOperation;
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
class UserLookupFlowTest {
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
                        String path = exchange.getRequestURI().getPath();
                        int index = calls.getAndIncrement();
                        String body;
                        int status;
                        if (path.equals("/demo/chat/token")) {
                            JsonNode form = new ObjectMapper().readTree(exchange.getRequestBody());
                            boolean valid =
                                    exchange.getRequestMethod().equals("POST")
                                            && form.path("grant_type")
                                                    .asText()
                                                    .equals("client_credentials")
                                            && form.path("client_id").asText().equals("test-id")
                                            && form.path("client_secret")
                                                    .asText()
                                                    .equals("test-secret");
                            String token = index == 0 ? "first" : "second";
                            paths.add("token");
                            status = valid ? 200 : 403;
                            body = "{\"access_token\":\"" + token + "\",\"expires_in\":3600}";
                        } else {
                            String auth = exchange.getRequestHeaders().getFirst("Authorization");
                            paths.add("user " + auth);
                            status =
                                    !path.equals("/demo/chat/users/user1")
                                                    || !exchange.getRequestMethod().equals("GET")
                                            ? 404
                                            : index == 1 ? 401 : index == 3 ? 503 : 200;
                            body =
                                    "{\"count\":1,\"entities\":[{\"username\":\"user1\",\"uuid\":\"example-uuid\",\"created\":9007199254740993,\"modified\":9223372036854775807,\"activated\":false,\"nickname\":\"访客\"}]}";
                        }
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
            GetUserDetailOperation operation =
                    UserLookup.fromProject(exampleProject(endpoint), "easemob");
            GetUserDetailFlow flow = new GetUserDetailFlow(operation);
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
                    new Thread(serving, "user-detail-worker").start();
                    worker.waitPullRegistered(Duration.ofSeconds(30));
                    String flowId = "java-user-detail-" + UUID.randomUUID();
                    GetUserDetailFlow.Request request = new GetUserDetailFlow.Request();
                    request.userId = "user1";
                    client.startFlow(flow, flowId, request);
                    FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                    assertEquals(
                            FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                    UserDetail user = result.getSingleOutput(UserDetail.class);
                    assertEquals(Long.MAX_VALUE, user.modifiedAtMilliseconds);
                    assertEquals(9007199254740993L, user.createdAtMilliseconds);
                    assertEquals("访客", user.nickname);
                    assertEquals(
                            java.util.Arrays.asList(
                                    "token",
                                    "user Bearer first",
                                    "token",
                                    "user Bearer second",
                                    "user Bearer second"),
                            new java.util.ArrayList<>(paths));
                }
                serving.get(30, TimeUnit.SECONDS);
            }
        } finally {
            provider.stop(0);
        }
    }

    private static LoadedProject exampleProject(String endpoint) throws java.io.IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("easemob-users", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("appKey", "demo#chat")
                        .put("clientId", "test-id")
                        .put("clientSecret", "test-secret");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("easemob", "easemob"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ObjectNode settings =
                json.createObjectNode()
                        .put("baseUrl", endpoint)
                        .put("timeout", "14.5s500ms")
                        .put("maxResponseBytes", 0);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "easemob",
                        "easemob",
                        "github.com/superdurable/dex-connectors-library/connectors/easemob/go",
                        "easemob",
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
