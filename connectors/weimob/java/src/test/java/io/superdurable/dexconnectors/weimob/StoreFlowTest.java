// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.weimob;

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
class StoreFlowTest {

  @TempDir Path directory;

  @Test
  void reusesStoreTokenWhenDexRetriesTheQuery() throws Exception {
    java.util.concurrent.atomic.AtomicInteger requests =
        new java.util.concurrent.atomic.AtomicInteger();
    WeimobClient weimob =
        WeimobClient.fromProject(
            exampleProject("https://dopen.weimob.com"),
            "weimob",
            request -> {
              int index = requests.incrementAndGet();
              assertEquals(index == 1, request.getUrl().contains("/oauth2/token?"));
              String body =
                  index == 1
                      ? "{\"access_token\":\"test-token\",\"expires_in\":7200}"
                      : "{\"code\":{\"errcode\":\"0\"},\"data\":{\"bosId\":19,\"bosName\":\"Test"
                            + " Store\"}}";
              return io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse.buffered(
                  index == 2 ? 503 : 200,
                  null,
                  body.getBytes(java.nio.charset.StandardCharsets.UTF_8));
            });
    StoreBasic output =
        read(
            new GetStoreBasicFlow(weimob.getStoreBasic()),
            new GetStoreBasicFlow.GetStoreBasicRequest(),
            StoreBasic.class);
    assertEquals(3, requests.get());
    assertEquals(
        WeimobClient.JSON.readTree("{\"storeID\":19,\"name\":\"Test Store\"}"),
        WeimobClient.JSON.readTree(WeimobClient.JSON.writeValueAsBytes(output)));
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
        new Thread(serving, "weimob-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        String flowId = "weimob-" + UUID.randomUUID();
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
    Scope scope = new Scope("weimob-directory", "preview");
    ObjectMapper json = new ObjectMapper();
    ConnectionStore connections = new ConnectionStore(objects, scope);
    connections.replaceCredential(
        new ConnectionKey("weimob", "weimob"), 0, material("private-test-key"));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ConnectionConfiguration entry =
        new ConnectionConfiguration(
            "weimob",
            "weimob",
            "github.com/superdurable/dex-connectors-library/connectors/weimob/go",
            "weimob",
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
        WeimobClient.JSON.createObjectNode().put("clientID", "test-id").put("clientSecret", key),
        null,
        "apiKey");
  }
}
