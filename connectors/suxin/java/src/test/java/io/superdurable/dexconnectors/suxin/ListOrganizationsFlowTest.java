// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.suxin;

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
class ListOrganizationsFlowTest {

    @TempDir Path directory;

    @Test
    void retriesAndReturnsListOrganizations() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/suxin/scenarios.json");
        JsonNode scenario =
                java.util.stream.StreamSupport.stream(
                                SuxinClient.JSON
                                        .readTree(Paths.get(fixture).toFile())
                                        .required("scenarios")
                                        .spliterator(),
                                false)
                        .filter(s -> s.path("name").asText().equals("listOrganizations-success"))
                        .findFirst()
                        .get();
        java.util.concurrent.atomic.AtomicInteger calls =
                new java.util.concurrent.atomic.AtomicInteger();
        SuxinClient provider =
                SuxinClient.fromProject(
                        exampleProject(),
                        "suxin",
                        request -> {
                            int index = calls.getAndIncrement();
                            boolean isToken = index % 2 == 0;
                            JsonNode exchange =
                                    scenario.required("exchanges").required(isToken ? 0 : 1);
                            assertEquals(exchange.required("method").asText(), request.getMethod());
                            if (isToken) {
                                assertEquals(
                                        "https://pc.suxin365.com/api/v1/auth/token",
                                        request.getUrl());
                                assertEquals(
                                        exchange.required("requestBody"),
                                        SuxinClient.JSON.readTree(request.getBody()));
                            } else {
                                assertEquals(
                                        "https://pc.suxin365.com/api/v1/org/list?userId=123456",
                                        request.getUrl());
                                assertEquals(
                                        "Bearer synthetic-token",
                                        request.getHeaders().get("Authorization"));
                            }
                            return io.superdurable.dexconnectors.sdk.providerhttp
                                    .ProviderHttpResponse.buffered(
                                    index == 1 ? 503 : 200,
                                    null,
                                    exchange.required("body")
                                            .asText()
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        });
        ListOrganizationsOutput value =
                read(
                        new ListOrganizationsFlow(provider.listOrganizations()),
                        SuxinClient.JSON.treeToValue(
                                scenario.required("input"),
                                ListOrganizationsFlow.OrganizationRequest.class),
                        ListOrganizationsOutput.class);
        assertEquals(
                scenario.required("expected").required("output"),
                SuxinClient.JSON.readTree(SuxinClient.JSON.writeValueAsBytes(value)));
        assertEquals(4, calls.get());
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
                new Thread(serving, "suxin-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "suxin-" + UUID.randomUUID();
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
        Scope scope = new Scope("suxin-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode().put("app_id", "app_test_123").put("api_key", "sk_test_123");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("suxin", "suxin"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "suxin",
                        "suxin",
                        "github.com/superdurable/dex-connectors-library/connectors/suxin/go",
                        "suxin",
                        json.createObjectNode()
                                .put("baseUrl", "https://pc.suxin365.com/")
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
