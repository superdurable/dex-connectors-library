// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.useasy;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import java.io.IOException;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

@Tag("dex-dev")
class AgentFlowTest {

  @TempDir Path directory;

  @Test
  void retriesAgentListingAndPersistsOnlyDirectoryMetadata() throws Exception {
    java.util.concurrent.atomic.AtomicInteger requests =
        new java.util.concurrent.atomic.AtomicInteger();
    UseasyClient useasy =
        UseasyClient.fromProject(
            exampleProject("https://openapi.useasy.cn"),
            "useasy",
            request -> {
              String body =
                  "{\"code\":\"200\",\"success\":true,\"data\":{\"list\":[{\"_id\":\"A1\",\"agentNumber\":\"8010\",\"status\":1,\"password\":\"unused\"}],\"page\":{\"pageSize\":20,\"pageNumber\":1,\"totalPage\":1,\"total\":1}}}";
              return io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse.buffered(
                  requests.incrementAndGet() == 1 ? 503 : 200,
                  null,
                  body.getBytes(java.nio.charset.StandardCharsets.UTF_8));
            });
    ListAgentsOutput output =
        read(
            new ListAgentsFlow(useasy.listAgents()),
            new ListAgentsFlow.ListAgentsRequest(),
            ListAgentsOutput.class);
    assertEquals(2, requests.get());
    assertEquals(
        UseasyClient.JSON.readTree(
            "{\"agents\":[{\"id\":\"A1\",\"number\":\"8010\",\"enabled\":true}],\"page\":1,\"total\":1,\"totalPages\":1}"),
        UseasyClient.JSON.readTree(UseasyClient.JSON.writeValueAsBytes(output)));
  }

  private <I, O> O read(Flow<I> flow, I input, Class<O> output) throws Exception {
    String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
    Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
    try (BlobCache cache =
            BlobCache.open(new BlobCacheConfig(directory.resolve("blobs").toString(), 16L << 20));
        Client client = new Client(registry, cache, new ClientOptions(address))) {
      FutureTask<Void> serving;
      O value;
      try (Worker worker =
          new Worker(registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
        serving =
            new FutureTask<>(
                () -> {
                  worker.start();
                  return null;
                });
        new Thread(serving, "useasy-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        String flowId = "useasy-" + UUID.randomUUID();
        client.startFlow(flow, flowId, input);
        FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        value = result.getSingleOutput(output);
      }
      serving.get(30, TimeUnit.SECONDS);
      return value;
    }
  }

  static LoadedProject exampleProject(String baseUrl) throws IOException {
    InMemoryObjectStore objects = new InMemoryObjectStore();
    Scope scope = new Scope("useasy-directory", "preview");
    ObjectMapper json = new ObjectMapper();
    ConnectionStore connections = new ConnectionStore(objects, scope);
    connections.replaceCredential(
        new ConnectionKey("useasy", "useasy"), 0, material("private-test-key"));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ConnectionConfiguration entry =
        new ConnectionConfiguration(
            "useasy",
            "useasy",
            "github.com/superdurable/dex-connectors-library/connectors/useasy/go",
            "useasy",
            json.createObjectNode()
                .put("baseUrl", baseUrl)
                .put("timeout", 0)
                .put("maxResponseBytes", 0));
    Configuration written =
        configs
            .writeConfiguration(0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
            .getConfiguration();
    return ProjectConfigurationLoader.loadProjectFromObjectStore(
        objects, scope, configs.freezeConfiguration(written.getRevision()), null);
  }

  static CredentialMaterial material(String key) {
    return new CredentialMaterial(
        UseasyClient.JSON.createObjectNode().put("app_id", "1011").put("secret_key", key),
        null,
        "apiKey");
  }
}
