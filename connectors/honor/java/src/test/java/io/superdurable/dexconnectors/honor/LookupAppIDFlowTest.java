// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.honor;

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
class LookupAppIDFlowTest {

    @TempDir Path directory;

    @Test
    void retriesAndReturnsLookupAppID() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/honor/scenarios.json");
        JsonNode scenario =
                java.util.stream.StreamSupport.stream(
                                HonorClient.JSON
                                        .readTree(Paths.get(fixture).toFile())
                                        .required("scenarios")
                                        .spliterator(),
                                false)
                        .filter(s -> s.path("name").asText().equals("lookupAppID-found"))
                        .findFirst()
                        .get();
        java.util.concurrent.atomic.AtomicInteger calls =
                new java.util.concurrent.atomic.AtomicInteger();
        HonorClient provider =
                HonorClient.fromProject(
                        exampleProject(),
                        "honor",
                        request -> {
                            int index = calls.getAndIncrement();
                            boolean isToken = index % 2 == 0;
                            JsonNode exchange =
                                    scenario.required("exchanges").required(isToken ? 0 : 1);
                            assertEquals(exchange.required("method").asText(), request.getMethod());
                            if (isToken) {
                                assertEquals(
                                        "https://iam.developer.honor.com/auth/token",
                                        request.getUrl());
                                assertEquals(
                                        "client_id=test-client&client_secret=test-secret&grant_type=client_credentials",
                                        new String(
                                                request.getBody(),
                                                java.nio.charset.StandardCharsets.UTF_8));
                            } else {
                                assertEquals(
                                        "https://appmarket-openapi-drcn.cloud.honor.com/openapi/v1/publish/get-app-id?pkgName=com.example.app",
                                        request.getUrl());
                                assertEquals(
                                        "Bearer test-token",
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
        LookupAppIDOutput value =
                read(
                        new LookupAppIDFlow(provider.lookupAppID()),
                        HonorClient.JSON.treeToValue(
                                scenario.required("input"), LookupAppIDFlow.PackageRequest.class),
                        LookupAppIDOutput.class);
        assertEquals(
                scenario.required("expected").required("output"),
                HonorClient.JSON.readTree(HonorClient.JSON.writeValueAsBytes(value)));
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
                new Thread(serving, "honor-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "honor-" + UUID.randomUUID();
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
        Scope scope = new Scope("honor-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("clientID", "test-client")
                        .put("clientSecret", "test-secret");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("honor", "honor"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "honor",
                        "honor",
                        "github.com/superdurable/dex-connectors-library/connectors/honor/go",
                        "honor",
                        json.createObjectNode().put("timeout", 0).put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
