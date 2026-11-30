// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oppo;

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
class GetPushQuotaFlowTest {

    @TempDir Path directory;

    @Test
    void retriesAndReturnsGetPushQuota() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/oppo/scenarios.json");
        JsonNode scenario =
                java.util.stream.StreamSupport.stream(
                                OppoClient.JSON
                                        .readTree(Paths.get(fixture).toFile())
                                        .required("scenarios")
                                        .spliterator(),
                                false)
                        .filter(s -> s.path("name").asText().equals("getPushQuota-found"))
                        .findFirst()
                        .get();
        java.util.concurrent.atomic.AtomicInteger calls =
                new java.util.concurrent.atomic.AtomicInteger();
        OppoClient provider =
                OppoClient.fromProject(
                        exampleProject(),
                        "oppo",
                        request -> {
                            int index = calls.getAndIncrement();
                            JsonNode exchange = scenario.required("exchanges").required(index % 2);
                            assertEquals(exchange.required("method").asText(), request.getMethod());
                            if (index % 2 == 0) {
                                assertEquals(
                                        "https://api.push.oppomobile.com"
                                                + exchange.required("path").asText(),
                                        request.getUrl());
                                String form =
                                        new String(
                                                request.getBody(),
                                                java.nio.charset.StandardCharsets.US_ASCII);
                                String timestamp = form.substring(form.lastIndexOf('=') + 1);
                                assertTrue(Long.parseLong(timestamp) > 0);
                                assertEquals(
                                        "app_key=test-app-key&sign="
                                                + signature(
                                                        "test-app-key"
                                                                + timestamp
                                                                + "test-master-secret")
                                                + "&timestamp="
                                                + timestamp,
                                        form);
                            } else {
                                assertEquals(
                                        "https://feedback.push.oppomobile.com"
                                                + exchange.required("path").asText(),
                                        request.getUrl());
                                assertEquals(
                                        "secret-token", request.getHeaders().get("Auth_token"));
                            }
                            return io.superdurable.dexconnectors.sdk.providerhttp
                                    .ProviderHttpResponse.buffered(
                                    index == 1 ? 503 : 200,
                                    null,
                                    exchange.required("body")
                                            .asText()
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        });
        GetPushQuotaOutput value =
                read(
                        new GetPushQuotaFlow(provider.getPushQuota()),
                        OppoClient.JSON.treeToValue(
                                scenario.required("input"), GetPushQuotaFlow.QuotaRequest.class),
                        GetPushQuotaOutput.class);
        assertEquals(
                scenario.required("expected").required("output"),
                OppoClient.JSON.readTree(OppoClient.JSON.writeValueAsBytes(value)));
        assertEquals(4, calls.get());
    }

    private static String signature(String message) {
        try {
            byte[] bytes = message.getBytes(java.nio.charset.StandardCharsets.UTF_8);
            byte[] digest = java.security.MessageDigest.getInstance("SHA-256").digest(bytes);
            return String.format("%064x", new java.math.BigInteger(1, digest));
        } catch (java.security.GeneralSecurityException missing) {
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
                new Thread(serving, "oppo-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "oppo-" + UUID.randomUUID();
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
        Scope scope = new Scope("oppo-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("appKey", "test-app-key")
                        .put("masterSecret", "test-master-secret");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("oppo", "oppo"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "oppo",
                        "oppo",
                        "github.com/superdurable/dex-connectors-library/connectors/oppo/go",
                        "oppo",
                        json.createObjectNode().put("timeout", 0).put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
