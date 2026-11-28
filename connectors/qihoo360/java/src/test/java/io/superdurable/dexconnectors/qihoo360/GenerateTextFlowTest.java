// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qihoo360;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;

@Tag("dex-dev")
class GenerateTextFlowTest {

    @TempDir Path directory;

    @Test
    void retriesGenerateText() throws Exception {
        Fixture api = new Fixture("generateText");
        GenerateTextOutput page =
                read(
                        new GenerateTextFlow(api.client.generateText()),
                        new GenerateTextFlow.TextGenerationRequest(
                                "Explain a deployment checkpoint.", 256),
                        GenerateTextOutput.class);
        assertEquals(
                api.scenario.path("expected").path("output"),
                new ObjectMapper().readTree(new ObjectMapper().writeValueAsBytes(page)));
        assertEquals(2, api.sent.get());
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
                new Thread(serving, "qihoo360-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "qihoo360-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                value = result.getSingleOutput(output);
            }
            serving.get(30, TimeUnit.SECONDS);
            return value;
        }
    }

    static final class Fixture implements ProviderHttpTransport {
        final java.util.concurrent.atomic.AtomicInteger sent =
                new java.util.concurrent.atomic.AtomicInteger();

        final Qihoo360Client client;

        final JsonNode scenario;

        Fixture(String operation) throws Exception {
            String path =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/qihoo360/scenarios.json");
            JsonNode recorded =
                    new ObjectMapper().readTree(Paths.get(path).toFile()).path("scenarios");
            scenario =
                    java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
                            .filter(s -> s.path("name").asText().equals(operation + "-generated"))
                            .findFirst()
                            .get();
            client = Qihoo360Client.fromProject(exampleProject(), "qihoo360", this);
        }

        @Override
        public ProviderHttpResponse send(ProviderHttpRequest request) throws IOException {
            JsonNode exchange = scenario.path("exchanges").get(0);
            assertEquals("https://api.360.cn/v1/chat/completions", request.getUrl());
            assertEquals("POST", request.getMethod());
            assertEquals(
                    "Bearer REDACTED_QIHOO_API_KEY", request.getHeaders().get("Authorization"));
            ObjectNode expected = exchange.path("requestBody").deepCopy();
            expected.put("model", "fixture-model");
            assertEquals(expected, new ObjectMapper().readTree(request.getBody()));
            int status = sent.incrementAndGet() == 1 ? 503 : 200;
            return ProviderHttpResponse.buffered(
                    status,
                    ProviderHttpHeaders.EMPTY,
                    exchange.path("body")
                            .asText()
                            .getBytes(java.nio.charset.StandardCharsets.UTF_8));
        }
    }

    static LoadedProject exampleProject() throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("qihoo360-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("api_key", "REDACTED_QIHOO_API_KEY");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("qihoo360", "qihoo360"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "qihoo360",
                        "qihoo360",
                        "github.com/superdurable/dex-connectors-library/connectors/qihoo360/go",
                        "qihoo360",
                        json.createObjectNode()
                                .put("model", "fixture-model")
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
