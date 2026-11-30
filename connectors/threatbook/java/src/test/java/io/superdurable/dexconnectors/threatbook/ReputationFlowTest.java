// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.threatbook;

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
class ReputationFlowTest {

  @TempDir Path directory;

  @Test
  void retriesLookupAndPersistsOnlyThreatLabels() throws Exception {
    java.util.concurrent.atomic.AtomicInteger requests =
        new java.util.concurrent.atomic.AtomicInteger();
    ThreatBookClient threatbook =
        ThreatBookClient.fromProject(
            exampleProject(),
            "threatbook",
            request -> {
              String body =
                  "{\"response_code\":0,\"verbose_msg\":\"Ok\",\"data\":{\"159.203.93.255\":{\"is_malicious\":true,\"confidence_level\":\"high\",\"severity\":\"medium\",\"judgments\":[\"Scanner\"],\"permalink\":\"https://example.invalid/reputation\"}}}";
              return io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse.buffered(
                  requests.incrementAndGet() == 1 ? 503 : 200,
                  null,
                  body.getBytes(java.nio.charset.StandardCharsets.UTF_8));
            });
    CheckIPReputationFlow.CheckIPReputationRequest input =
        new CheckIPReputationFlow.CheckIPReputationRequest();
    input.ipAddress = "159.203.93.255";
    CheckIPReputationOutput output =
        read(
            new CheckIPReputationFlow(threatbook.checkIPReputation()),
            input,
            CheckIPReputationOutput.class);
    assertEquals(2, requests.get());
    assertEquals(
        ThreatBookClient.JSON.readTree(
            "{\"confidenceLevel\":\"high\",\"isMalicious\":true,\"judgments\":[\"Scanner\"],\"severity\":\"medium\"}"),
        ThreatBookClient.JSON.readTree(ThreatBookClient.JSON.writeValueAsBytes(output)));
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
        new Thread(serving, "threatbook-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        String flowId = "threatbook-" + UUID.randomUUID();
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
    Scope scope = new Scope("threatbook-directory", "preview");
    ObjectMapper json = new ObjectMapper();
    ConnectionStore connections = new ConnectionStore(objects, scope);
    connections.replaceCredential(
        new ConnectionKey("threatbook", "threatbook"), 0, material("test-secret"));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ConnectionConfiguration entry =
        new ConnectionConfiguration(
            "threatbook",
            "threatbook",
            "github.com/superdurable/dex-connectors-library/connectors/threatbook/go",
            "threatbook",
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
        ThreatBookClient.JSON.createObjectNode().put("apiKey", key), null, "apiKey");
  }
}
