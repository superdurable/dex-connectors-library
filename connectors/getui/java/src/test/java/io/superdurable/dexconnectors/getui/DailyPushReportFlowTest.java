// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.getui;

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
class DailyPushReportFlowTest {

    @TempDir Path directory;

    @Test
    void retriesAndReturnsDailyPushReport() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/getui/scenarios.json");
        JsonNode scenario =
                java.util.stream.StreamSupport.stream(
                                GetuiClient.JSON
                                        .readTree(Paths.get(fixture).toFile())
                                        .required("scenarios")
                                        .spliterator(),
                                false)
                        .filter(s -> s.path("name").asText().equals("getDailyPushReport-found"))
                        .findFirst()
                        .get();
        java.util.concurrent.atomic.AtomicInteger calls =
                new java.util.concurrent.atomic.AtomicInteger();
        GetuiClient provider =
                GetuiClient.fromProject(
                        exampleProject(),
                        "getui",
                        request -> {
                            int index = calls.getAndIncrement();
                            JsonNode recorded =
                                    scenario.required("exchanges").required(index == 0 ? 0 : 1);
                            assertEquals(
                                    "https://restapi.getui.com"
                                            + recorded.required("path").asText(),
                                    request.getUrl());
                            assertEquals(recorded.required("method").asText(), request.getMethod());
                            if (index == 0) {
                                JsonNode auth = GetuiClient.JSON.readTree(request.getBody());
                                String stamp = auth.required("timestamp").asText();
                                assertEquals("test-appkey", auth.required("appkey").asText());
                                assertEquals(
                                        GetuiClient.hash(
                                                "test-appkey" + stamp + "test-mastersecret"),
                                        auth.required("sign").asText());
                            } else assertEquals("test-token", request.getHeaders().get("Token"));
                            return io.superdurable.dexconnectors.sdk.providerhttp
                                    .ProviderHttpResponse.buffered(
                                    index == 1 ? 503 : 200,
                                    null,
                                    recorded.required("body")
                                            .asText()
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        });
        GetDailyPushReportOutput value =
                read(
                        new GetDailyPushReportFlow(provider.getDailyPushReport()),
                        GetuiClient.JSON.treeToValue(
                                scenario.required("input"),
                                GetDailyPushReportFlow.ReportSelection.class),
                        GetDailyPushReportOutput.class);
        assertEquals(
                scenario.required("expected").required("output"),
                GetuiClient.JSON.readTree(GetuiClient.JSON.writeValueAsBytes(value)));
        assertEquals(3, calls.get());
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
                new Thread(serving, "getui-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "getui-" + UUID.randomUUID();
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
        Scope scope = new Scope("getui-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("appId", "test-app")
                        .put("appKey", "test-appkey")
                        .put("masterSecret", "test-mastersecret");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("getui", "getui"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "getui",
                        "getui",
                        "github.com/superdurable/dex-connectors-library/connectors/getui/go",
                        "getui",
                        json.createObjectNode().put("timeout", 0).put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
