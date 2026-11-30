// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zego;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;

@Tag("dex-dev")
class RoomUserCountFlowTest {

    @TempDir Path directory;

    @Test
    void retriesAndReturnsRoomUserCount() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/zego/scenarios.json");
        JsonNode scenario =
                java.util.stream.StreamSupport.stream(
                                ZegoClient.JSON
                                        .readTree(Paths.get(fixture).toFile())
                                        .required("scenarios")
                                        .spliterator(),
                                false)
                        .filter(s -> s.path("name").asText().equals("getRoomUserCount-success"))
                        .findFirst()
                        .get();
        JsonNode exchange = scenario.required("exchanges").required(0);
        java.util.concurrent.atomic.AtomicInteger calls =
                new java.util.concurrent.atomic.AtomicInteger();
        Set<String> nonces = java.util.concurrent.ConcurrentHashMap.newKeySet();
        ZegoClient provider =
                ZegoClient.fromProject(
                        exampleProject(),
                        "zego",
                        request -> {
                            assertEquals("GET", request.getMethod());
                            java.net.URI uri = java.net.URI.create(request.getUrl());
                            assertEquals("zim-api.zego.im", uri.getHost());
                            java.util.Map<String, String> query = new java.util.HashMap<>();
                            for (String pair : uri.getRawQuery().split("&")) {
                                String[] parts = pair.split("=", 2);
                                query.put(parts[0], parts[1]);
                            }
                            assertEquals("room-1", query.get("RoomId"));
                            assertEquals("1", query.get("Limit"));
                            String nonce = query.get("SignatureNonce");
                            assertTrue(nonce.matches("[0-9a-f]{16}"));
                            assertTrue(nonces.add(nonce));
                            assertEquals(
                                    signature(nonce, query.get("Timestamp")),
                                    query.get("Signature"));
                            return io.superdurable.dexconnectors.sdk.providerhttp
                                    .ProviderHttpResponse.buffered(
                                    calls.incrementAndGet() == 1 ? 503 : 200,
                                    null,
                                    exchange.required("body")
                                            .asText()
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        });
        GetRoomUserCountOutput value =
                read(
                        new GetRoomUserCountFlow(provider.getRoomUserCount()),
                        ZegoClient.JSON.treeToValue(
                                scenario.required("input"),
                                GetRoomUserCountFlow.RoomSelection.class),
                        GetRoomUserCountOutput.class);
        assertEquals(
                scenario.required("expected").required("output"),
                ZegoClient.JSON.readTree(ZegoClient.JSON.writeValueAsBytes(value)));
        assertEquals(2, calls.get());
    }

    private static String signature(String nonce, String timestamp) {
        try {
            byte[] digest =
                    java.security.MessageDigest.getInstance("MD5")
                            .digest(
                                    ("12345" + nonce + "test-secret" + timestamp)
                                            .getBytes(java.nio.charset.StandardCharsets.US_ASCII));
            return String.format("%032x", new java.math.BigInteger(1, digest));
        } catch (java.security.NoSuchAlgorithmException missing) {
            throw new AssertionError(missing);
        }
    }

    private <I, O> O read(Flow<I> flow, I input, Class<O> output) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        directory.resolve("blobs").toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address))) {
            FutureTask<Void> serving;
            O value;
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
                new Thread(serving, "zego-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "zego-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                value = result.getSingleOutput(output);
            }
            serving.get(30, TimeUnit.SECONDS);
            return value;
        }
    }

    static LoadedProject exampleProject() throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("zego-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode().put("appId", "12345").put("serverSecret", "test-secret");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("zego", "zego"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "zego",
                        "zego",
                        "github.com/superdurable/dex-connectors-library/connectors/zego/go",
                        "zego",
                        json.createObjectNode().put("timeout", 0).put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
