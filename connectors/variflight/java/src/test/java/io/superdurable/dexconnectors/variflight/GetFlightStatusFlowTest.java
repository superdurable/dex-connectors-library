// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.variflight;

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
class GetFlightStatusFlowTest {

  @TempDir Path directory;

  @Test
  void retriesGetFlightStatus() throws Exception {
    Fixture api = new Fixture("getFlightStatus");
    GetFlightStatusOutput page =
        read(
            new GetFlightStatusFlow(api.client.getFlightStatus()),
            new GetFlightStatusFlow.FlightStatusRequest("GX8915", "2026-11-13"),
            GetFlightStatusOutput.class);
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
        new Thread(serving, "variflight-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        String flowId = "variflight-" + UUID.randomUUID();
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

    final VariFlightClient client;

    final JsonNode scenario;

    Fixture(String operation) throws Exception {
      String path =
          System.getenv()
              .getOrDefault(
                  "CONNECTOR_CONFORMANCE_FIXTURE",
                  "../../../conformance/connectors/variflight/scenarios.json");
      JsonNode recorded = new ObjectMapper().readTree(Paths.get(path).toFile()).path("scenarios");
      scenario =
          java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
              .filter(s -> s.path("name").asText().equals(operation + "-success"))
              .findFirst()
              .get();
      client =
          VariFlightClient.fromProject(
              exampleProject(),
              "variflight",
              request -> {
                assertEquals("GET", request.getMethod());
                assertEquals("application/json", request.getHeaders().get("Accept"));
                assertEquals(
                    "https://open-al.variflight.com/api/flight?appid=test-app&date=2026-11-13&fnum=GX8915&lang=EN&token=64a2586610dc0f478324b575cb9820a5",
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
    Scope scope = new Scope("variflight-directory", "preview");
    ObjectMapper json = new ObjectMapper();
    ObjectNode credentials =
        json.createObjectNode().put("appID", "test-app").put("appSecurity", "test-secret");
    ConnectionStore connections = new ConnectionStore(objects, scope);
    connections.replaceCredential(
        new ConnectionKey("variflight", "variflight"),
        0,
        new CredentialMaterial(credentials, null, "apiKey"));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ConnectionConfiguration entry =
        new ConnectionConfiguration(
            "variflight",
            "variflight",
            "github.com/superdurable/dex-connectors-library/connectors/variflight/go",
            "variflight",
            json.createObjectNode().put("timeout", 0).put("maxResponseBytes", 0));
    Configuration written =
        configs
            .writeConfiguration(0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
            .getConfiguration();
    return ProjectConfigurationLoader.loadProjectFromObjectStore(
        objects, scope, configs.freezeConfiguration(written.getRevision()), null);
  }
}
