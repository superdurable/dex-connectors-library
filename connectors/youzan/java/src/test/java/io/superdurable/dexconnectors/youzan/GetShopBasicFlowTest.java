// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.youzan;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;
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
class GetShopBasicFlowTest {

  @TempDir Path directory;

  @Test
  void retriesGetShopBasic() throws Exception {
    Fixture api = new Fixture("getShopBasic");
    ShopBasic page =
        read(
            new GetShopBasicFlow(api.client.getShopBasic()),
            new GetShopBasicFlow.ShopBasicRequest(),
            ShopBasic.class);
    assertEquals(
        api.scenario.path("expected").path("output"),
        new ObjectMapper().readTree(new ObjectMapper().writeValueAsBytes(page)));
    assertEquals(2, api.sent.get());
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
        new Thread(serving, "youzan-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        String flowId = "youzan-" + UUID.randomUUID();
        client.startFlow(flow, flowId, input);
        FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        value = result.getSingleOutput(output);
      }
      serving.get(30, TimeUnit.SECONDS);
      return value;
    }
  }

  static final class Fixture {
    final java.util.concurrent.atomic.AtomicInteger sent =
        new java.util.concurrent.atomic.AtomicInteger();

    final YouzanClient client;

    final JsonNode scenario;

    Fixture(String operation) throws Exception {
      String path =
          System.getenv()
              .getOrDefault(
                  "CONNECTOR_CONFORMANCE_FIXTURE",
                  "../../../conformance/connectors/youzan/scenarios.json");
      JsonNode recorded = new ObjectMapper().readTree(Paths.get(path).toFile()).path("scenarios");
      scenario =
          java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
              .filter(s -> s.path("name").asText().equals(operation + "-found"))
              .findFirst()
              .get();
      client =
          YouzanClient.fromProject(
              exampleProject(),
              "youzan",
              request -> {
                assertEquals("POST", request.getMethod());
                assertEquals("application/json", request.getHeaders().get("Accept"));
                assertEquals(
                    "https://shop-fixture.example/api/youzan.shop.basic.get/3.0.0?access_token=sample-test-token",
                    request.getUrl());
                int status = sent.incrementAndGet() == 1 ? 503 : 200;
                byte[] bytes =
                    scenario
                        .path("exchanges")
                        .get(0)
                        .path("body")
                        .asText()
                        .getBytes(java.nio.charset.StandardCharsets.UTF_8);
                return new io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse(
                    status, null, new java.io.ByteArrayInputStream(bytes), null);
              });
    }
  }

  static LoadedProject exampleProject() throws IOException {
    InMemoryObjectStore objects = new InMemoryObjectStore();
    Scope scope = new Scope("youzan-directory", "preview");
    ObjectMapper json = new ObjectMapper();
    ObjectNode credentials = json.createObjectNode().put("accessToken", "sample-test-token");
    ConnectionStore connections = new ConnectionStore(objects, scope);
    connections.replaceCredential(
        new ConnectionKey("youzan", "youzan"),
        0,
        new CredentialMaterial(credentials, null, "apiKey"));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ConnectionConfiguration entry =
        new ConnectionConfiguration(
            "youzan",
            "youzan",
            "github.com/superdurable/dex-connectors-library/connectors/youzan/go",
            "youzan",
            json.createObjectNode()
                .put("baseUrl", "https://shop-fixture.example")
                .put("timeout", 0)
                .put("maxResponseBytes", 0));
    Configuration written =
        configs
            .writeConfiguration(0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
            .getConfiguration();
    return ProjectConfigurationLoader.loadProjectFromObjectStore(
        objects, scope, configs.freezeConfiguration(written.getRevision()), null);
  }
}
