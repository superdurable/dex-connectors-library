// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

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
class RecordFlowTest {

  @TempDir Path directory;

  @Test
  void retriesGetRecord() throws Exception {
    try (Fixture api = new Fixture("getRecord-success")) {
      GetRecordFlow.GetRecordRequest input =
          AirtableClient.JSON.treeToValue(
              api.scenario.required("input"), GetRecordFlow.GetRecordRequest.class);
      Record output = read(new GetRecordFlow(api.client.getRecord()), input, Record.class);
      assertEquals(
          api.scenario.required("expected").required("output"),
          AirtableClient.JSON.readTree(AirtableClient.JSON.writeValueAsBytes(output)));
      assertEquals(2, api.sent.get());
    }
  }

  @Test
  void retriesListRecords() throws Exception {
    try (Fixture api = new Fixture("listRecords-success")) {
      ListRecordsInput input =
          AirtableClient.JSON.treeToValue(api.scenario.required("input"), ListRecordsInput.class);
      RecordPage output =
          read(new ListRecordsFlow(api.client.listRecords()), input, RecordPage.class);
      assertEquals(
          api.scenario.required("expected").required("output"),
          AirtableClient.JSON.readTree(AirtableClient.JSON.writeValueAsBytes(output)));
      assertEquals(2, api.sent.get());
    }
  }

  @Test
  void retriesDeleteRecord() throws Exception {
    try (Fixture api = new Fixture("deleteRecord-retries-absence-after-dispatch")) {
      DeleteRecordFlow.DeleteRecordRequest input =
          AirtableClient.JSON.treeToValue(
              api.scenario.required("input"), DeleteRecordFlow.DeleteRecordRequest.class);
      DeletedRecord output =
          read(new DeleteRecordFlow(api.client.deleteRecord()), input, DeletedRecord.class);
      assertEquals(
          api.scenario.required("expected").required("output"),
          AirtableClient.JSON.readTree(AirtableClient.JSON.writeValueAsBytes(output)));
      assertEquals(3, api.sent.get());
    }
  }

  @Test
  void retriesCreateRecord() throws Exception {
    verifyCreateRetry("createRecord-retries-deferred-write");
    verifyCreateRetry("createRecord-lost-response-then-created");
  }

  private void verifyCreateRetry(String scenario) throws Exception {
    try (Fixture api = new Fixture(scenario)) {
      CreateRecordInput input =
          AirtableClient.JSON.treeToValue(api.scenario.required("input"), CreateRecordInput.class);
      Record output = read(new CreateRecordFlow(api.client.createRecord()), input, Record.class);
      assertEquals(
          api.scenario.required("expected").required("output"),
          AirtableClient.JSON.readTree(AirtableClient.JSON.writeValueAsBytes(output)));
      assertEquals(2, api.sent.get());
    }
  }

  @Test
  void retriesUpsertRecords() throws Exception {
    try (Fixture api = new Fixture("upsertRecords-transport-after-send-converges")) {
      UpsertRecordsInput input =
          AirtableClient.JSON.treeToValue(api.scenario.required("input"), UpsertRecordsInput.class);
      UpsertedRecords output =
          read(new UpsertRecordsFlow(api.client.upsertRecords()), input, UpsertedRecords.class);
      assertEquals(
          api.scenario.required("expected").required("output"),
          AirtableClient.JSON.readTree(AirtableClient.JSON.writeValueAsBytes(output)));
      assertEquals(2, api.sent.get());
    }
  }

  @Test
  void retriesUpdateRecords() throws Exception {
    try (Fixture api = new Fixture("updateRecords-transport-after-send-converges")) {
      UpdateRecordsInput input =
          AirtableClient.JSON.treeToValue(api.scenario.required("input"), UpdateRecordsInput.class);
      UpdatedRecords output =
          read(new UpdateRecordsFlow(api.client.updateRecords()), input, UpdatedRecords.class);
      assertEquals(
          api.scenario.required("expected").required("output"),
          AirtableClient.JSON.readTree(AirtableClient.JSON.writeValueAsBytes(output)));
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
        new Thread(serving, "airtable-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        String flowId = "airtable-" + UUID.randomUUID();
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

    final AirtableClient client;

    final JsonNode scenario;

    Fixture(String operation) throws Exception {
      String path =
          System.getenv()
              .getOrDefault(
                  "CONNECTOR_CONFORMANCE_FIXTURE",
                  "../../../conformance/connectors/airtable/scenarios.json");
      JsonNode recorded = new ObjectMapper().readTree(Paths.get(path).toFile()).path("scenarios");
      scenario =
          java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
              .filter(s -> s.path("name").asText().equals(operation))
              .findFirst()
              .get();
      server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
      try {
        client =
            AirtableClient.fromProject(
                exampleProject("http://127.0.0.1:" + server.getAddress().getPort()), "airtable");

        server.createContext(
            "/",
            request -> {
              try {
                int index = sent.getAndIncrement();
                JsonNode exchange =
                    scenario
                        .required("exchanges")
                        .required(scenario.has("intermediate") ? index : Math.max(0, index - 1));
                if (!exchange.required("method").asText().equals(request.getRequestMethod())
                    || !(exchange.required("path").asText())
                        .equals(request.getRequestURI().toString())
                    || !"application/json".equals(request.getRequestHeaders().getFirst("Accept"))
                    || !"Bearer airtable-test-token-never-persist"
                        .equals(request.getRequestHeaders().getFirst("Authorization"))) {
                  request.sendResponseHeaders(400, -1);
                  return;
                }
                if (exchange.has("requestBody")
                    && !exchange
                        .required("requestBody")
                        .equals(AirtableClient.JSON.readTree(request.getRequestBody())))
                  throw new IOException("unexpected record body");
                if ("after-send".equals(exchange.path("transportFailure").asText())) return;
                int status =
                    index == 0 && !scenario.has("intermediate")
                        ? 503
                        : exchange.required("status").intValue();
                String responseBody = exchange.required("body").asText();
                byte[] body = responseBody.getBytes(java.nio.charset.StandardCharsets.UTF_8);
                request.sendResponseHeaders(status, body.length == 0 ? -1 : body.length);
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
    Scope scope = new Scope("airtable-directory", "preview");
    ObjectMapper json = new ObjectMapper();
    ObjectNode credentials =
        json.createObjectNode().put("personal_access_token", "airtable-test-token-never-persist");
    ConnectionStore connections = new ConnectionStore(objects, scope);
    connections.replaceCredential(
        new ConnectionKey("airtable", "airtable"),
        0,
        new CredentialMaterial(credentials, null, "apiKey"));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ConnectionConfiguration entry =
        new ConnectionConfiguration(
            "airtable",
            "airtable",
            "github.com/superdurable/dex-connectors-library/connectors/airtable/go",
            "airtable",
            json.createObjectNode().put("endpoint", baseUrl).put("maxResponseBytes", 0));

    Configuration written =
        configs
            .writeConfiguration(0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
            .getConfiguration();
    return ProjectConfigurationLoader.loadProjectFromObjectStore(
        objects, scope, configs.freezeConfiguration(written.getRevision()), null);
  }
}
