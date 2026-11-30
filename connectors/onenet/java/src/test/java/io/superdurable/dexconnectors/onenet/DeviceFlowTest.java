// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.onenet;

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
class DeviceFlowTest {

  @TempDir Path directory;

  @Test
  void retriesAndReturnsOnlyDeviceMetadata() throws Exception {
    java.util.concurrent.atomic.AtomicInteger reads =
        new java.util.concurrent.atomic.AtomicInteger();
    JsonNode scenario =
        OneNetClient.JSON
            .readTree(
                Paths.get(
                        System.getenv()
                            .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/onenet/scenarios.json"))
                    .toFile())
            .required("scenarios")
            .get(0);
    JsonNode exchange = scenario.required("exchanges").get(0);
    OneNetClient client =
        OneNetClient.fromProject(
            exampleProject("https://iot-api.heclouds.com"),
            "onenet",
            req -> {
              assertEquals("GET", req.getMethod());
              assertTrue(req.getUrl().contains("/device/detail?device_name="));
              assertTrue(
                  req.getHeaders()
                      .get("Authorization")
                      .startsWith("version=2022-05-01&res=userid%2F130037&et="));
              return io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse.buffered(
                  reads.incrementAndGet() == 1 ? 503 : 200,
                  null,
                  exchange
                      .required("body")
                      .asText()
                      .getBytes(java.nio.charset.StandardCharsets.UTF_8));
            });
    DeviceDetail detail =
        read(
            new QueryDeviceDetailFlow(client.queryDeviceDetail()),
            new QueryDeviceDetailInput(
                scenario.required("input").required("deviceName").textValue()),
            DeviceDetail.class);
    assertEquals(
        scenario.required("expected").required("output"),
        OneNetClient.JSON.readTree(OneNetClient.JSON.writeValueAsBytes(detail)));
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
        new Thread(serving, "onenet-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        String flowId = "onenet-" + UUID.randomUUID();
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
    Scope scope = new Scope("onenet-directory", "preview");
    ObjectMapper json = new ObjectMapper();
    ConnectionStore connections = new ConnectionStore(objects, scope);
    connections.replaceCredential(
        new ConnectionKey("onenet", "onenet"), 0, material("dGVzdC1hY2Nlc3Mta2V5"));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ConnectionConfiguration entry =
        new ConnectionConfiguration(
            "onenet",
            "onenet",
            "github.com/superdurable/dex-connectors-library/connectors/onenet/go",
            "onenet",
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
        OneNetClient.JSON
            .createObjectNode()
            .put("userId", "130037")
            .put("accessKey", key)
            .put("productId", "demo123"),
        null,
        "apiKey");
  }
}
