// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.huaweicloud;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpHeaders;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;

@Tag("dex-dev")
class ListAccessibleProjectsFlowTest {

    @TempDir Path directory;

    @Test
    void retriesAndReturnsListAccessibleProjects() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/huaweicloud/scenarios.json");
        JsonNode scenario =
                java.util.stream.StreamSupport.stream(
                                HuaweiCloudClient.JSON
                                        .readTree(Paths.get(fixture).toFile())
                                        .required("scenarios")
                                        .spliterator(),
                                false)
                        .filter(s -> s.path("name").asText().equals("listAccessibleProjects-found"))
                        .findFirst()
                        .get();
        java.util.concurrent.atomic.AtomicInteger calls =
                new java.util.concurrent.atomic.AtomicInteger();
        HuaweiCloudClient provider =
                HuaweiCloudClient.fromProject(
                        exampleProject(),
                        "huaweicloud",
                        request -> {
                            int index = calls.getAndIncrement();
                            boolean isToken = index % 2 == 0;
                            JsonNode exchange =
                                    scenario.required("exchanges").required(isToken ? 0 : 1);
                            assertEquals(exchange.required("method").asText(), request.getMethod());
                            if (isToken) {
                                assertEquals(
                                        "https://iam.myhuaweicloud.com/v3/auth/tokens",
                                        request.getUrl());
                                assertEquals(
                                        exchange.required("requestBody"),
                                        HuaweiCloudClient.JSON.readTree(request.getBody()));
                            } else {
                                assertEquals(
                                        "https://iam.myhuaweicloud.com/v3/auth/projects",
                                        request.getUrl());
                                assertEquals(
                                        "test-token-" + index / 2,
                                        request.getHeaders().get("X-Auth-Token"));
                            }
                            return io.superdurable.dexconnectors.sdk.providerhttp
                                    .ProviderHttpResponse.buffered(
                                    index == 1 ? 503 : exchange.required("status").intValue(),
                                    isToken
                                            ? new ProviderHttpHeaders(
                                                    Collections.singletonMap(
                                                            "X-Subject-Token",
                                                            Collections.singletonList(
                                                                    "test-token-" + index / 2)))
                                            : ProviderHttpHeaders.EMPTY,
                                    exchange.required("body")
                                            .asText()
                                            .getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        });
        ListAccessibleProjectsOutput value =
                read(
                        new ListAccessibleProjectsFlow(provider.listAccessibleProjects()),
                        HuaweiCloudClient.JSON.treeToValue(
                                scenario.required("input"),
                                ListAccessibleProjectsFlow.ProjectListRequest.class),
                        ListAccessibleProjectsOutput.class);
        assertEquals(
                scenario.required("expected").required("output"),
                HuaweiCloudClient.JSON.readTree(HuaweiCloudClient.JSON.writeValueAsBytes(value)));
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
                new Thread(serving, "huaweicloud-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "huaweicloud-" + UUID.randomUUID();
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
        Scope scope = new Scope("huaweicloud-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials =
                json.createObjectNode()
                        .put("account_name", "example-account")
                        .put("iam_username", "example-user")
                        .put("iam_password", "synthetic-test-password");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("huaweicloud", "huaweicloud"),
                0,
                new CredentialMaterial(credentials, null, "api_key"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "huaweicloud",
                        "huaweicloud",
                        "github.com/superdurable/dex-connectors-library/connectors/huaweicloud/go",
                        "huaweicloud",
                        json.createObjectNode().put("timeout", 0).put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
