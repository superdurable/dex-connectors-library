// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rongcloud;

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
class UserPresenceFlowTest {

    @TempDir Path directory;

    @Test
    void retriesAndReturnsUserPresence() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/rongcloud/scenarios.json");
        JsonNode scenario =
                java.util.stream.StreamSupport.stream(
                                RongCloudClient.JSON
                                        .readTree(Paths.get(fixture).toFile())
                                        .required("scenarios")
                                        .spliterator(),
                                false)
                        .filter(s -> s.path("name").asText().equals("checkUserOnline-online"))
                        .findFirst()
                        .get();
        JsonNode exchange = scenario.required("exchanges").required(0);
        java.util.concurrent.atomic.AtomicInteger calls =
                new java.util.concurrent.atomic.AtomicInteger();
        Set<String> nonces = java.util.concurrent.ConcurrentHashMap.newKeySet();
        RongCloudClient provider =
                RongCloudClient.fromProject(
                        exampleProject(),
                        "rongcloud",
                        request -> {
                            assertEquals("POST", request.getMethod());
                            assertEquals(
                                    "https://fixture.example.test"
                                            + exchange.required("path").asText(),
                                    request.getUrl());
                            assertEquals(
                                    "userId=user123",
                                    new String(
                                            request.getBody(),
                                            java.nio.charset.StandardCharsets.US_ASCII));
                            String nonce = request.getHeaders().get("Nonce");
                            assertTrue(nonce.matches("[0-9a-f]{18}"));
                            assertTrue(nonces.add(nonce));
                            String timestamp = request.getHeaders().get("Timestamp");
                            assertTrue(Long.parseLong(timestamp) > 0);
                            assertEquals("REDACTED_APP_KEY", request.getHeaders().get("App-Key"));
                            assertEquals(
                                    signature(nonce, timestamp),
                                    request.getHeaders().get("Signature"));
                            return io.superdurable.dexconnectors.sdk.providerhttp
                                    .ProviderHttpResponse.buffered(
                                    calls.incrementAndGet() == 1 ? 503 : 200,
                                    null,
                                    exchange.required("body")
                                            .asText()
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        });
        CheckUserOnlineOutput value =
                read(
                        new CheckUserOnlineFlow(provider.checkUserOnline()),
                        RongCloudClient.JSON.treeToValue(
                                scenario.required("input"), CheckUserOnlineInput.class),
                        CheckUserOnlineOutput.class);
        assertEquals(
                scenario.required("expected").required("output"),
                RongCloudClient.JSON.readTree(RongCloudClient.JSON.writeValueAsBytes(value)));
        assertEquals(2, calls.get());
    }

    private static String signature(String nonce, String timestamp) {
        try {
            byte[] digest =
                    java.security.MessageDigest.getInstance("SHA-1")
                            .digest(
                                    ("REDACTED_APP_SECRET" + nonce + timestamp)
                                            .getBytes(java.nio.charset.StandardCharsets.US_ASCII));
            return String.format("%040x", new java.math.BigInteger(1, digest));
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
                        new FutureTask<>(() -> {
                            worker.start();
                            return null;
                        });
                new Thread(serving, "rongcloud-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "rongcloud-" + UUID.randomUUID();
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
        Scope scope = new Scope("rongcloud-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("app_key", "REDACTED_APP_KEY")
                        .put("app_secret", "REDACTED_APP_SECRET");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("rongcloud", "rongcloud"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "rongcloud",
                        "rongcloud",
                        "github.com/superdurable/dex-connectors-library/connectors/rongcloud/go",
                        "rongcloud",
                        json.createObjectNode()
                                .put("baseUrl", "https://fixture.example.test/")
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
