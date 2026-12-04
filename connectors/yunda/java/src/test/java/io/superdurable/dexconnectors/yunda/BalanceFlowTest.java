// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.yunda;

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
class BalanceFlowTest {

  @TempDir Path directory;

  @Test
  void retriesInternalProviderFailureAndPersistsWaybillCounts() throws Exception {
    java.util.concurrent.atomic.AtomicInteger requests =
        new java.util.concurrent.atomic.AtomicInteger();
    YundaClient yunda =
        YundaClient.fromProject(
            exampleProject(),
            "yunda",
            request -> {
              int index = requests.incrementAndGet();
              String body =
                  index == 1
                      ? "{\"code\":\"7777\",\"result\":false}"
                      : "{\"code\":\"0000\",\"result\":true,\"data\":{\"status\":\"1\",\"free_num\":\"1\",\"remain_num\":\"2\",\"msg\":\"private\"}}";
              return io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse.buffered(
                  200, null, body.getBytes(java.nio.charset.StandardCharsets.UTF_8));
            });
    GetWaybillBalanceOutput output =
        read(
            new GetWaybillBalanceFlow(yunda.getWaybillBalance()),
            new GetWaybillBalanceFlow.GetWaybillBalanceRequest(),
            GetWaybillBalanceOutput.class);
    assertEquals(2, requests.get());
    assertEquals(
        YundaClient.JSON.readTree("{\"freeCount\":1,\"paidCount\":2}"),
        YundaClient.JSON.readTree(YundaClient.JSON.writeValueAsBytes(output)));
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
        new Thread(serving, "yunda-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        String flowId = "yunda-" + UUID.randomUUID();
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
    Scope scope = new Scope("yunda-directory", "preview");
    ObjectMapper json = new ObjectMapper();
    ConnectionStore connections = new ConnectionStore(objects, scope);
    connections.replaceCredential(
        new ConnectionKey("yunda", "yunda"), 0, material("private-test-key"));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ConnectionConfiguration entry =
        new ConnectionConfiguration(
            "yunda",
            "yunda",
            "github.com/superdurable/dex-connectors-library/connectors/yunda/go",
            "yunda",
            json.createObjectNode().put("timeout", 0).put("maxResponseBytes", 0));
    Configuration written =
        configs
            .writeConfiguration(0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
            .getConfiguration();
    return ProjectConfigurationLoader.loadProjectFromObjectStore(
        objects, scope, configs.freezeConfiguration(written.getRevision()), null);
  }

  static CredentialMaterial material(String key) {
    return new CredentialMaterial(
        YundaClient.JSON
            .createObjectNode()
            .put("appKey", "999999")
            .put("appSecret", key)
            .put("partnerID", "test-partner")
            .put("baimaSecret", "test-secret"),
        null,
        "apiKey");
  }
}
