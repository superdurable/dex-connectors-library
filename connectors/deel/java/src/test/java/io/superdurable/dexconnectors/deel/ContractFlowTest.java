// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpServer;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

@Tag("dex-dev")
class ContractFlowTest {

  @TempDir Path directory;

  @Test
  void retriesGetContract() throws Exception {
    try (Fixture api = new Fixture("getContract-found")) {
      GetContractFlow.GetContractRequest input =
          DeelClient.JSON.treeToValue(
              api.scenario.required("input"), GetContractFlow.GetContractRequest.class);
      ContractStatus output =
          read(new GetContractFlow(api.client.getContract()), input, ContractStatus.class);
      assertEquals(
          api.scenario.required("expected").required("output"),
          DeelClient.JSON.valueToTree(output));
      assertEquals(2, api.sent.get());
    }
  }

  @Test
  void retriesListContracts() throws Exception {
    try (Fixture api = new Fixture("listContracts-listed")) {
      ListContractsFlow.ListContractsRequest input =
          DeelClient.JSON.treeToValue(
              api.scenario.required("input"), ListContractsFlow.ListContractsRequest.class);
      ContractPage output =
          read(new ListContractsFlow(api.client.listContracts()), input, ContractPage.class);
      assertEquals(
          api.scenario.required("expected").required("output"),
          DeelClient.JSON.valueToTree(output));
      assertEquals(2, api.sent.get());
    }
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
        new Thread(serving, "deel-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        String flowId = "deel-" + UUID.randomUUID();
        client.startFlow(flow, flowId, input);
        FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        value = result.getSingleOutput(output);
      }
      serving.get(30, TimeUnit.SECONDS);
      return value;
    }
  }

  static final class Fixture implements AutoCloseable {
    final HttpServer server;
    final java.util.concurrent.atomic.AtomicInteger sent =
        new java.util.concurrent.atomic.AtomicInteger();

    final DeelClient client;

    final JsonNode scenario;

    Fixture(String operation) throws Exception {
      String path =
          System.getenv()
              .getOrDefault(
                  "CONNECTOR_CONFORMANCE_FIXTURE",
                  "../../../conformance/connectors/deel/scenarios.json");
      JsonNode recorded = new ObjectMapper().readTree(Paths.get(path).toFile()).path("scenarios");
      scenario =
          java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
              .filter(s -> s.path("name").asText().equals(operation))
              .findFirst()
              .get();
      server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
      try {
        client =
            DeelClient.fromProject(
                exampleProject("http://127.0.0.1:" + server.getAddress().getPort() + "/rest"),
                "deel");
        JsonNode exchange = scenario.required("exchanges").get(0);
        String expectedPath =
            "/rest"
                + exchange.required("path").asText()
                + (operation.startsWith("list") ? "?after_cursor=next&limit=10" : "");
        server.createContext(
            "/",
            request -> {
              try {
                if (!"GET".equals(request.getRequestMethod())
                    || !expectedPath.equals(request.getRequestURI().toString())
                    || !"application/json".equals(request.getRequestHeaders().getFirst("Accept"))
                    || !"Bearer sample-deel-api-token"
                        .equals(request.getRequestHeaders().getFirst("Authorization"))) {
                  request.sendResponseHeaders(400, -1);
                  return;
                }
                int status = sent.incrementAndGet() == 1 ? 503 : 200;
                byte[] body =
                    exchange
                        .required("body")
                        .asText()
                        .getBytes(java.nio.charset.StandardCharsets.UTF_8);
                request.sendResponseHeaders(status, body.length);
                request.getResponseBody().write(body);
              } finally {
                request.close();
              }
            });
        server.start();
      } catch (Exception failure) {
        server.stop(0);
        throw failure;
      }
    }

    @Override
    public void close() {
      server.stop(0);
    }
  }

  static LoadedProject exampleProject(String baseUrl) throws IOException {
    InMemoryObjectStore objects = new InMemoryObjectStore();
    Scope scope = new Scope("deel-directory", "preview");
    ObjectMapper json = new ObjectMapper();
    ObjectNode credentials = json.createObjectNode().put("api_token", "sample-deel-api-token");
    ConnectionStore connections = new ConnectionStore(objects, scope);
    connections.replaceCredential(
        new ConnectionKey("deel", "deel"), 0, new CredentialMaterial(credentials, null, "apiKey"));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ConnectionConfiguration entry =
        new ConnectionConfiguration(
            "deel",
            "deel",
            "github.com/superdurable/dex-connectors-library/connectors/deel/go",
            "deel",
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
}
