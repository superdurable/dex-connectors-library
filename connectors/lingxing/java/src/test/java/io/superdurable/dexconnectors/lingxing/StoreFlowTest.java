// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lingxing;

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
  void retriesStoreListingWithoutIssuingAnotherToken() throws Exception {
    java.util.concurrent.atomic.AtomicInteger tokens =
        new java.util.concurrent.atomic.AtomicInteger();
    java.util.concurrent.atomic.AtomicInteger reads =
        new java.util.concurrent.atomic.AtomicInteger();
    JsonNode scenario =
        LingxingClient.JSON
            .readTree(
                Paths.get(
                        System.getenv()
                            .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/lingxing/scenarios.json"))
                    .toFile())
            .required("scenarios")
            .get(0);
    LingxingClient client =
        LingxingClient.fromProject(
            exampleProject("https://openapi.lingxing.com"),
            "lingxing",
            request -> {
              boolean isToken = request.getUrl().endsWith("/api/auth-server/oauth/access-token");
              JsonNode exchange = scenario.required("exchanges").get(isToken ? 0 : 1);
              assertEquals(exchange.required("method").textValue(), request.getMethod());
              int status = 200;
              if (isToken) tokens.incrementAndGet();
              else {
                assertEquals(
                    "Bearer REDACTED_ACCESS_TOKEN", request.getHeaders().get("Authorization"));
                assertTrue(request.getUrl().contains("/erp/sc/data/seller/lists?"));
                if (reads.incrementAndGet() == 1) status = 503;
              }
              return io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse.buffered(
                  status,
                  null,
                  exchange
                      .required("body")
                      .textValue()
                      .getBytes(java.nio.charset.StandardCharsets.UTF_8));
            });
    StoreList stores =
        read(new ListStoresFlow(client.listStores()), new ListStoresInput(), StoreList.class);
    assertEquals(
        scenario.required("expected").required("output"),
        LingxingClient.JSON.readTree(LingxingClient.JSON.writeValueAsBytes(stores)));
    assertEquals(1, tokens.get());
    assertEquals(2, reads.get());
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
        new Thread(serving, "lingxing-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        String flowId = "lingxing-" + UUID.randomUUID();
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
    Scope scope = new Scope("lingxing-directory", "preview");
    ObjectMapper json = new ObjectMapper();
    ConnectionStore connections = new ConnectionStore(objects, scope);
    connections.replaceCredential(
        new ConnectionKey("lingxing", "lingxing"), 0, material("REDACTED_APP_SECRET"));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ConnectionConfiguration entry =
        new ConnectionConfiguration(
            "lingxing",
            "lingxing",
            "github.com/superdurable/dex-connectors-library/connectors/lingxing/go",
            "lingxing",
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
        LingxingClient.JSON
            .createObjectNode()
            .put("app_id", "REDACTED-APP-ID1")
            .put("app_secret", key),
        null,
        "apiKey");
  }
}
