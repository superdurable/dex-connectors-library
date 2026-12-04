// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kf5;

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
class TicketFlowTest {

    @TempDir Path directory;

    @Test
    void retriesAndReturnsOnlyMetadata() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/kf5/scenarios.json");
        JsonNode scenario =
                java.util.stream.StreamSupport.stream(
                                KF5Client.JSON
                                        .readTree(Paths.get(fixture).toFile())
                                        .required("scenarios")
                                        .spliterator(),
                                false)
                        .filter(s -> s.path("name").asText().equals("getTicket-wide-id"))
                        .findFirst()
                        .get();
        JsonNode exchange = scenario.required("exchanges").required(0);
        java.util.concurrent.atomic.AtomicInteger calls =
                new java.util.concurrent.atomic.AtomicInteger();
        KF5Client provider =
                KF5Client.fromProject(
                        exampleProject(),
                        "kf5",
                        request -> {
                            assertEquals("GET", request.getMethod());
                            assertEquals(
                                    "https://sample.kf5.com" + exchange.required("path").asText(),
                                    request.getUrl());
                            assertEquals(
                                    exchange.required("requestHeaders")
                                            .required("Authorization")
                                            .required(0)
                                            .asText(),
                                    request.getHeaders().get("Authorization"));
                            return io.superdurable.dexconnectors.sdk.providerhttp
                                    .ProviderHttpResponse.buffered(
                                    calls.incrementAndGet() == 1 ? 503 : 200,
                                    null,
                                    exchange.required("body")
                                            .asText()
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        });
        GetTicketOutput value =
                read(
                        new GetTicketFlow(provider.getTicket()),
                        KF5Client.JSON.treeToValue(
                                scenario.required("input"), GetTicketInput.class),
                        GetTicketOutput.class);
        assertEquals(
                scenario.required("expected").required("output"),
                KF5Client.JSON.readTree(KF5Client.JSON.writeValueAsBytes(value)));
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
                new Thread(serving, "kf5-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "kf5-" + UUID.randomUUID();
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
        Scope scope = new Scope("kf5-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("subdomain", "sample")
                        .put("email", "agent@example.com")
                        .put("apiToken", "private-token");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("kf5", "kf5"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "kf5",
                        "kf5",
                        "github.com/superdurable/dex-connectors-library/connectors/kf5/go",
                        "kf5",
                        json.createObjectNode().put("timeout", 0).put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
