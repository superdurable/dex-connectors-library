// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.vivo;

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
class GetOnlineVersionFlowTest {

    @TempDir Path directory;

    @Test
    void retriesAndReturnsGetOnlineVersion() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/vivo/scenarios.json");
        JsonNode scenario =
                java.util.stream.StreamSupport.stream(
                                VivoClient.JSON
                                        .readTree(Paths.get(fixture).toFile())
                                        .required("scenarios")
                                        .spliterator(),
                                false)
                        .filter(s -> s.path("name").asText().equals("getOnlineVersion-success"))
                        .findFirst()
                        .get();
        java.util.concurrent.atomic.AtomicInteger calls =
                new java.util.concurrent.atomic.AtomicInteger();
        VivoClient provider =
                VivoClient.fromProject(
                        exampleProject(),
                        "vivo",
                        request -> {
                            int index = calls.getAndIncrement();
                            JsonNode exchange = scenario.required("exchanges").required(0);
                            assertEquals(exchange.required("method").asText(), request.getMethod());
                            assertEquals(
                                    "https://developer-api.vivo.com.cn"
                                            + exchange.required("path").asText(),
                                    request.getUrl());
                            JsonNode body = VivoClient.JSON.readTree(request.getBody());
                            assertEquals("test-account", body.required("account").asText());
                            assertEquals(
                                    exchange.required("requestBody").required("bizParam"),
                                    body.required("bizParam"));
                            assertTrue(body.required("timestamp").asLong() > 0);
                            String message =
                                    "account=test-account&bizParam="
                                            + body.required("bizParam")
                                            + "&timestamp="
                                            + body.required("timestamp");
                            assertEquals(signature(message), body.required("sign").asText());
                            return io.superdurable.dexconnectors.sdk.providerhttp
                                    .ProviderHttpResponse.buffered(
                                    index == 0 ? 503 : 200,
                                    null,
                                    exchange.required("body")
                                            .asText()
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        });
        GetOnlineVersionOutput value =
                read(
                        new GetOnlineVersionFlow(provider.getOnlineVersion()),
                        VivoClient.JSON.treeToValue(
                                scenario.required("input"),
                                GetOnlineVersionFlow.PackageRequest.class),
                        GetOnlineVersionOutput.class);
        assertEquals(
                scenario.required("expected").required("output"),
                VivoClient.JSON.readTree(VivoClient.JSON.writeValueAsBytes(value)));
        assertEquals(2, calls.get());
    }

    private static String signature(String message) {
        try {
            byte[] bytes = message.getBytes(java.nio.charset.StandardCharsets.UTF_8);
            javax.crypto.Mac hmac = javax.crypto.Mac.getInstance("HmacSHA256");
            hmac.init(
                    new javax.crypto.spec.SecretKeySpec(
                            "test-secret".getBytes(java.nio.charset.StandardCharsets.UTF_8),
                            "HmacSHA256"));
            byte[] digest = hmac.doFinal(bytes);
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
                new Thread(serving, "vivo-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "vivo-" + UUID.randomUUID();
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
        Scope scope = new Scope("vivo-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode().put("account", "test-account").put("secret", "test-secret");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("vivo", "vivo"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "vivo",
                        "vivo",
                        "github.com/superdurable/dex-connectors-library/connectors/vivo/go",
                        "vivo",
                        json.createObjectNode().put("timeout", 0).put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
