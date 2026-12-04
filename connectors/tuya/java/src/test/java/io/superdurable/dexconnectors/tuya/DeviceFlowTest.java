// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tuya;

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
        TuyaClient.JSON
            .readTree(
                Paths.get(
                        System.getenv()
                            .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../conformance/connectors/tuya/scenarios.json"))
                    .toFile())
            .required("scenarios")
            .get(0);

    TuyaClient client =
        TuyaClient.fromProject(
            exampleProject("https://openapi.tuyacn.com"),
            "tuya",
            req -> {
              assertEquals("GET", req.getMethod());
              int call = reads.incrementAndGet();
              boolean token = call % 2 == 1;
              JsonNode exchange = scenario.required("exchanges").get(token ? 0 : 1);
              assertEquals(
                  "https://openapi.tuyacn.com"
                      + exchange.required("path").asText()
                      + (token ? "?grant_type=1" : ""),
                  req.getUrl());
              assertEquals("sample-client-id", req.getHeaders().get("Client_id"));
              assertEquals(
                  token ? null : "sample-access-token", req.getHeaders().get("Access_token"));
              return io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse.buffered(
                  call == 2 ? 503 : 200,
                  null,
                  exchange
                      .required("body")
                      .asText()
                      .getBytes(java.nio.charset.StandardCharsets.UTF_8));
            });
    DeviceDetail detail =
        read(
            new GetDeviceDetailsFlow(client.getDeviceDetails()),
            new GetDeviceDetailsInput(scenario.required("input").required("deviceId").textValue()),
            DeviceDetail.class);
    assertEquals(
        scenario.required("expected").required("output"),
        TuyaClient.JSON.readTree(TuyaClient.JSON.writeValueAsBytes(detail)));
    assertEquals(4, reads.get());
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
        new Thread(serving, "tuya-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        String flowId = "tuya-" + UUID.randomUUID();
        client.startFlow(flow, flowId, input);
        FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        value = result.getSingleOutput(output);
      }
      serving.get(30, TimeUnit.SECONDS);
      return value;
    }
  }

  static LoadedProject exampleProject(String endpoint) throws IOException {
    InMemoryObjectStore objects = new InMemoryObjectStore();
    Scope scope = new Scope("tuya-directory", "preview");
    ObjectMapper json = new ObjectMapper();
    ConnectionStore connections = new ConnectionStore(objects, scope);
    connections.replaceCredential(
        new ConnectionKey("tuya", "tuya"), 0, material("sample-client-secret"));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ConnectionConfiguration entry =
        new ConnectionConfiguration(
            "tuya",
            "tuya",
            "github.com/superdurable/dex-connectors-library/connectors/tuya/go",
            "tuya",
            json.createObjectNode()
                .put("endpoint", endpoint)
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
        TuyaClient.JSON
            .createObjectNode()
            .put("client_id", "sample-client-id")
            .put("client_secret", key),
        null,
        "apiKey");
  }
}
