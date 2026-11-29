// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shixiseng;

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
class IndustriesFlowTest {

    @TempDir Path directory;

    @Test
    void retriesAndReturnsOnlyMetadata() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/shixiseng/scenarios.json");
        JsonNode scenario =
                java.util.stream.StreamSupport.stream(
                                ShixisengClient.JSON
                                        .readTree(Paths.get(fixture).toFile())
                                        .required("scenarios")
                                        .spliterator(),
                                false)
                        .filter(s -> s.path("name").asText().equals("listIndustries-mixed-case"))
                        .findFirst()
                        .get();
        JsonNode exchange = scenario.required("exchanges").required(0);
        java.util.concurrent.atomic.AtomicInteger calls =
                new java.util.concurrent.atomic.AtomicInteger();
        ShixisengClient provider =
                ShixisengClient.fromProject(
                        exampleProject(),
                        "shixiseng",
                        request -> {
                            assertEquals("GET", request.getMethod());
                            java.net.URI uri = java.net.URI.create(request.getUrl());
                            assertEquals(
                                    "https://open.shixiseng.com/industry/list",
                                    request.getUrl().split("\\?")[0]);
                            String authorization =
                                    new String(
                                            java.util.Base64.getDecoder()
                                                    .decode(
                                                            request.getHeaders()
                                                                    .get("Authorization")),
                                            java.nio.charset.StandardCharsets.UTF_8);
                            assertTrue(authorization.matches("merchant-id:[0-9]+"));
                            String timestamp =
                                    authorization.substring(authorization.indexOf(':') + 1);
                            byte[] digest;
                            try {
                                digest =
                                        java.security.MessageDigest.getInstance("MD5")
                                                .digest(
                                                        ("merchant-idmerchant-secret" + timestamp)
                                                                .getBytes(
                                                                        java.nio.charset
                                                                                .StandardCharsets
                                                                                .UTF_8));
                            } catch (java.security.NoSuchAlgorithmException e) {
                                throw new AssertionError(e);
                            }
                            assertEquals(
                                    String.format(
                                            java.util.Locale.ROOT,
                                            "sign=%032X",
                                            new java.math.BigInteger(1, digest)),
                                    uri.getRawQuery());
                            assertEquals("text/html", request.getHeaders().get("Accept"));
                            return io.superdurable.dexconnectors.sdk.providerhttp
                                    .ProviderHttpResponse.buffered(
                                    calls.incrementAndGet() == 1 ? 503 : 200,
                                    null,
                                    exchange.required("body")
                                            .asText()
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        });
        ListIndustriesOutput value =
                read(
                        new ListIndustriesFlow(provider.listIndustries()),
                        ShixisengClient.JSON.treeToValue(
                                scenario.required("input"), ListIndustriesInput.class),
                        ListIndustriesOutput.class);
        assertEquals(
                scenario.required("expected").required("output"),
                ShixisengClient.JSON.readTree(ShixisengClient.JSON.writeValueAsBytes(value)));
        assertEquals(2, calls.get());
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
                new Thread(serving, "shixiseng-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "shixiseng-" + UUID.randomUUID();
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
        Scope scope = new Scope("shixiseng-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("appID", "merchant-id")
                        .put("appSecret", "merchant-secret");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("shixiseng", "shixiseng"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "shixiseng",
                        "shixiseng",
                        "github.com/superdurable/dex-connectors-library/connectors/shixiseng/go",
                        "shixiseng",
                        json.createObjectNode().put("timeout", 0).put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
