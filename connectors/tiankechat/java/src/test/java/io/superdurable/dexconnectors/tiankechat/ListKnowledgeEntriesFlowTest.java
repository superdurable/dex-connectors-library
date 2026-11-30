// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tiankechat;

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
class ListKnowledgeEntriesFlowTest {

    @TempDir Path directory;

    @Test
    void retriesAndReturnsListKnowledgeEntries() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/tiankechat/scenarios.json");
        JsonNode scenario =
                java.util.stream.StreamSupport.stream(
                                TiankeChatClient.JSON
                                        .readTree(Paths.get(fixture).toFile())
                                        .required("scenarios")
                                        .spliterator(),
                                false)
                        .filter(
                                s ->
                                        s.path("name")
                                                .asText()
                                                .equals("listKnowledgeEntries-signed-limits"))
                        .findFirst()
                        .get();
        java.util.concurrent.atomic.AtomicInteger calls =
                new java.util.concurrent.atomic.AtomicInteger();
        Set<String> nonces = java.util.concurrent.ConcurrentHashMap.newKeySet();
        TiankeChatClient provider =
                TiankeChatClient.fromProject(
                        exampleProject(),
                        "tiankechat",
                        request -> {
                            int index = calls.getAndIncrement();
                            JsonNode exchange = scenario.required("exchanges").required(0);
                            assertEquals("GET", request.getMethod());
                            assertEquals(
                                    "https://chat.open-code.cn/api/openapi/knowledge?limit=10&page=2",
                                    request.getUrl());
                            assertTrue(request.getBody() == null || request.getBody().length == 0);
                            Map<String, String> headers = request.getHeaders();
                            assertEquals("application/json", headers.get("Accept"));
                            assertEquals("ap_REDACTED_APP_ID", headers.get("X-App-Id"));
                            String nonce = headers.get("X-Nonce");
                            assertTrue(nonce.matches("[0-9a-f]{32}"));
                            assertTrue(nonces.add(nonce));
                            assertSignature(
                                    headers.get("X-Signature"),
                                    Long.parseLong(headers.get("X-Timestamp")),
                                    nonce);
                            return io.superdurable.dexconnectors.sdk.providerhttp
                                    .ProviderHttpResponse.buffered(
                                    index == 0 ? 503 : 200,
                                    null,
                                    exchange.required("body")
                                            .asText()
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        });
        ListKnowledgeEntriesOutput value =
                read(
                        new ListKnowledgeEntriesFlow(provider.listKnowledgeEntries()),
                        TiankeChatClient.JSON.treeToValue(
                                scenario.required("input"), ListKnowledgeEntriesInput.class),
                        ListKnowledgeEntriesOutput.class);
        assertEquals(
                scenario.required("expected").required("output"),
                TiankeChatClient.JSON.readTree(TiankeChatClient.JSON.writeValueAsBytes(value)));
        assertEquals(2, calls.get());
    }

    private static void assertSignature(String signature, long timestamp, String nonce) {
        try {
            java.nio.charset.Charset charset = java.nio.charset.StandardCharsets.UTF_8;
            String payload =
                    String.join(
                            "\n",
                            Long.toString(timestamp),
                            nonce,
                            "GET",
                            "/api/openapi/knowledge?limit=10&page=2",
                            "");
            javax.crypto.Mac mac = javax.crypto.Mac.getInstance("HmacSHA256");
            mac.init(
                    new javax.crypto.spec.SecretKeySpec(
                            "tks_REDACTED_APP_SECRET".getBytes(charset), "HmacSHA256"));
            assertEquals(TiankeChatClient.hex(mac.doFinal(payload.getBytes(charset))), signature);
        } catch (java.security.GeneralSecurityException failure) {
            throw new AssertionError(failure);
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
                new Thread(serving, "tiankechat-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "tiankechat-" + UUID.randomUUID();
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
        Scope scope = new Scope("tiankechat-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("app_id", "ap_REDACTED_APP_ID")
                        .put("app_secret", "tks_REDACTED_APP_SECRET");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("tiankechat", "tiankechat"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "tiankechat",
                        "tiankechat",
                        "github.com/superdurable/dex-connectors-library/connectors/tiankechat/go",
                        "tiankechat",
                        json.createObjectNode()
                                .put("baseUrl", "https://chat.open-code.cn/")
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
