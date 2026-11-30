// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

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
class TaskFlowTest {

  @TempDir Path directory;

  @Test
  void retriesGetTask() throws Exception {
    try (Fixture api = new Fixture("getTask-success")) {
      GetTaskFlow.GetTaskRequest input =
          TodoistClient.JSON.treeToValue(
              api.scenario.required("input"), GetTaskFlow.GetTaskRequest.class);
      Task output = read(new GetTaskFlow(api.client.getTask()), input, Task.class);
      assertEquals(
          api.scenario.required("expected").required("output"),
          TodoistClient.JSON.valueToTree(output));
      assertEquals(2, api.sent.get());
    }
  }

  @Test
  void retriesListTasks() throws Exception {
    try (Fixture api = new Fixture("listTasks-success")) {
      ListTasksFlow.ListTasksRequest input =
          TodoistClient.JSON.treeToValue(
              api.scenario.required("input"), ListTasksFlow.ListTasksRequest.class);
      TaskPage output = read(new ListTasksFlow(api.client.listTasks()), input, TaskPage.class);
      assertEquals(
          api.scenario.required("expected").required("output"),
          TodoistClient.JSON.valueToTree(output));
      assertEquals(2, api.sent.get());
    }
  }

  @Test
  void retriesDeleteTask() throws Exception {
    try (Fixture api = new Fixture("deleteTask-success")) {
      DeleteTaskFlow.DeleteTaskRequest input =
          TodoistClient.JSON.treeToValue(
              api.scenario.required("input"), DeleteTaskFlow.DeleteTaskRequest.class);
      DeleteTaskOutcome output =
          read(new DeleteTaskFlow(api.client.deleteTask()), input, DeleteTaskOutcome.class);
      assertEquals(
          api.scenario.required("expected").required("output"),
          TodoistClient.JSON.valueToTree(output));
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
            new FutureTask<>(() -> {
              worker.start();
              return null;
            });
        new Thread(serving, "todoist-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        String flowId = "todoist-" + UUID.randomUUID();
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

    final TodoistClient client;

    final JsonNode scenario;

    Fixture(String operation) throws Exception {
      String path =
          System.getenv()
              .getOrDefault(
                  "CONNECTOR_CONFORMANCE_FIXTURE",
                  "../../../../conformance/connectors/doist/todoist/scenarios.json");
      JsonNode recorded = new ObjectMapper().readTree(Paths.get(path).toFile()).path("scenarios");
      scenario =
          java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
              .filter(s -> s.path("name").asText().equals(operation))
              .findFirst()
              .get();
      server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
      try {
        client =
            TodoistClient.fromProject(
                exampleProject("http://127.0.0.1:" + server.getAddress().getPort() + "/api/v1"),
                "todoist");
        JsonNode exchange = scenario.required("exchanges").get(0);
        String expectedPath =
            exchange.required("path").asText()
                + (operation.startsWith("list")
                    ? "?cursor="
                        + scenario.required("input").required("cursor").asText()
                        + "&limit="
                        + scenario.required("input").required("limit").asInt()
                        + "&project_id="
                        + scenario.required("input").required("projectId").asText()
                    : "");
        server.createContext(
            "/",
            request -> {
              try {
                if (!exchange.required("method").asText().equals(request.getRequestMethod())
                    || !expectedPath.equals(request.getRequestURI().toString())
                    || !"application/json".equals(request.getRequestHeaders().getFirst("Accept"))
                    || !"Bearer todoist-test-token-never-persist"
                        .equals(request.getRequestHeaders().getFirst("Authorization"))) {
                  request.sendResponseHeaders(400, -1);
                  return;
                }
                int status =
                    sent.incrementAndGet() == 1 ? 503 : exchange.required("status").intValue();
                byte[] body =
                    exchange
                        .required("body")
                        .asText()
                        .getBytes(java.nio.charset.StandardCharsets.UTF_8);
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
    Scope scope = new Scope("todoist-directory", "preview");
    ObjectMapper json = new ObjectMapper();
    ObjectNode credentials =
        json.createObjectNode().put("api_token", "todoist-test-token-never-persist");
    ConnectionStore connections = new ConnectionStore(objects, scope);
    connections.replaceCredential(
        new ConnectionKey("todoist", "todoist"),
        0,
        new CredentialMaterial(credentials, null, "apiKey"));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ConnectionConfiguration entry =
        new ConnectionConfiguration(
            "todoist",
            "todoist",
            "github.com/superdurable/dex-connectors-library/connectors/doist/todoist/go",
            "todoist",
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
