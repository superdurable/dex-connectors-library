// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.submail;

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
class BalanceFlowTest {

    @TempDir Path directory;

    @Test
    void retriesAndReturnsOnlyMetadata() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/submail/scenarios.json");
        JsonNode scenario =
                java.util.stream.StreamSupport.stream(
                                SubmailClient.JSON
                                        .readTree(Paths.get(fixture).toFile())
                                        .required("scenarios")
                                        .spliterator(),
                                false)
                        .filter(s -> s.path("name").asText().equals("getSMSBalance-precision"))
                        .findFirst()
                        .get();
        JsonNode exchange = scenario.required("exchanges").required(0);
        java.util.concurrent.atomic.AtomicInteger calls =
                new java.util.concurrent.atomic.AtomicInteger();
        SubmailClient provider =
                SubmailClient.fromProject(
                        exampleProject(),
                        "submail",
                        request -> {
                            assertEquals("POST", request.getMethod());
                            assertEquals(
                                    "https://api-v4.mysubmail.com/balance/sms.json",
                                    request.getUrl());
                            assertEquals(
                                    "appid=test-app-id&signature=test-app-key",
                                    new String(
                                            request.getBody(),
                                            java.nio.charset.StandardCharsets.UTF_8));
                            assertEquals("application/json", request.getHeaders().get("Accept"));
                            assertEquals(
                                    "application/x-www-form-urlencoded",
                                    request.getHeaders().get("Content-Type"));
                            return io.superdurable.dexconnectors.sdk.providerhttp
                                    .ProviderHttpResponse.buffered(
                                    calls.incrementAndGet() == 1 ? 503 : 200,
                                    null,
                                    exchange.required("body")
                                            .asText()
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        });
        SMSBalance value =
                read(
                        new GetSMSBalanceFlow(provider.getSMSBalance()),
                        SubmailClient.JSON.treeToValue(
                                scenario.required("input"), GetSMSBalanceInput.class),
                        SMSBalance.class);
        assertEquals(
                scenario.required("expected").required("output"),
                SubmailClient.JSON.readTree(SubmailClient.JSON.writeValueAsBytes(value)));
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
                new Thread(serving, "submail-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "submail-" + UUID.randomUUID();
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
        Scope scope = new Scope("submail-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode().put("appId", "test-app-id").put("appKey", "test-app-key");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("submail", "submail"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "submail",
                        "submail",
                        "github.com/superdurable/dex-connectors-library/connectors/submail/go",
                        "submail",
                        json.createObjectNode().put("timeout", 0).put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
