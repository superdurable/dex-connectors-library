// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.quanshi;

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
class ListRoomsFlowTest {

    @TempDir Path directory;

    @Test
    void retriesAndReturnsListRooms() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/quanshi/scenarios.json");
        JsonNode scenario =
                java.util.stream.StreamSupport.stream(
                                QuanshiClient.JSON
                                        .readTree(Paths.get(fixture).toFile())
                                        .required("scenarios")
                                        .spliterator(),
                                false)
                        .filter(s -> s.path("name").asText().equals("listRooms-listed"))
                        .findFirst()
                        .get();
        java.util.concurrent.atomic.AtomicInteger calls =
                new java.util.concurrent.atomic.AtomicInteger();
        Set<String> nonces = new HashSet<>();
        QuanshiClient provider =
                QuanshiClient.fromProject(
                        exampleProject(),
                        "quanshi",
                        request -> {
                            int index = calls.getAndIncrement();
                            boolean isToken = index % 2 == 0;
                            JsonNode exchange =
                                    scenario.required("exchanges").required(isToken ? 0 : 1);
                            assertEquals(exchange.required("method").asText(), request.getMethod());
                            assertEquals(
                                    "https://openapi-beta.quanshicloud.com"
                                            + exchange.required("path").asText(),
                                    request.getUrl());
                            assertEquals(
                                    exchange.required("requestBody"),
                                    QuanshiClient.JSON.readTree(request.getBody()));
                            Map<String, String> headers = request.getHeaders();
                            if (isToken) {
                                String nonce = headers.get("Nonce");
                                assertTrue(nonce.matches("[0-9a-f]{32}"));
                                assertTrue(nonces.add(nonce));
                                assertEquals("REDACTED_APP_ID", headers.get("Appid"));
                                long time = Long.parseLong(headers.get("Curtime"));
                                assertTrue(time > 0);
                                java.security.MessageDigest sha1;
                                try {
                                    sha1 = java.security.MessageDigest.getInstance("SHA-1");
                                } catch (java.security.NoSuchAlgorithmException unavailable) {
                                    throw new AssertionError(unavailable);
                                }
                                byte[] signature =
                                        sha1.digest(
                                                ("REDACTED_APP_SECRET" + nonce + time)
                                                        .getBytes(
                                                                java.nio.charset.StandardCharsets
                                                                        .UTF_8));
                                assertEquals(
                                        String.format(
                                                Locale.ROOT,
                                                "%040x",
                                                new java.math.BigInteger(1, signature)),
                                        headers.get("Checksum"));
                            } else assertEquals("REDACTED_ACCESS_TOKEN", headers.get("Token"));
                            return io.superdurable.dexconnectors.sdk.providerhttp
                                    .ProviderHttpResponse.buffered(
                                    index == 1 ? 503 : 200,
                                    null,
                                    exchange.required("body")
                                            .asText()
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        });
        ListRoomsOutput value =
                read(
                        new ListRoomsFlow(provider.listRooms()),
                        QuanshiClient.JSON.treeToValue(
                                scenario.required("input"), ListRoomsFlow.RoomRequest.class),
                        ListRoomsOutput.class);
        assertEquals(
                scenario.required("expected").required("output"),
                QuanshiClient.JSON.readTree(QuanshiClient.JSON.writeValueAsBytes(value)));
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
                new Thread(serving, "quanshi-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "quanshi-" + UUID.randomUUID();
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
        Scope scope = new Scope("quanshi-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("app_id", "REDACTED_APP_ID")
                        .put("app_secret", "REDACTED_APP_SECRET");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("quanshi", "quanshi"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "quanshi",
                        "quanshi",
                        "github.com/superdurable/dex-connectors-library/connectors/quanshi/go",
                        "quanshi",
                        json.createObjectNode()
                                .put("baseUrl", "https://openapi-beta.quanshicloud.com/")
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
