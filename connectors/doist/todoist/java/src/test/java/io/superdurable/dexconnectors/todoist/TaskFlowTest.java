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

  @Test
  void retriesCloseTask() throws Exception {
    try (Fixture api = new Fixture("closeTask-success")) {
      CloseTaskFlow.CloseTaskRequest input =
          TodoistClient.JSON.treeToValue(
              api.scenario.required("input"), CloseTaskFlow.CloseTaskRequest.class);
      ClosedTask output = read(new CloseTaskFlow(api.client.closeTask()), input, ClosedTask.class);
      assertEquals(
          api.scenario.required("expected").required("output"),
          TodoistClient.JSON.valueToTree(output));
      assertEquals(2, api.sent.get());
    }
  }

  @Test
  void retriesReopenTask() throws Exception {
    try (Fixture api = new Fixture("reopenTask-success")) {
      ReopenTaskFlow.ReopenTaskRequest input =
          TodoistClient.JSON.treeToValue(
              api.scenario.required("input"), ReopenTaskFlow.ReopenTaskRequest.class);
      ReopenedTask output =
          read(new ReopenTaskFlow(api.client.reopenTask()), input, ReopenedTask.class);
      assertEquals(
          api.scenario.required("expected").required("output"),
          TodoistClient.JSON.valueToTree(output));
      assertEquals(2, api.sent.get());
    }
  }

  @Test
  void retriesUpdateTaskContent() throws Exception {
    try (Fixture api = new Fixture("updateTaskContent-readback-confirmed")) {
      UpdateTaskContentFlow.UpdateTaskContentRequest input =
          TodoistClient.JSON.treeToValue(
              api.scenario.required("input"), UpdateTaskContentFlow.UpdateTaskContentRequest.class);
      Task output =
          read(new UpdateTaskContentFlow(api.client.updateTaskContent()), input, Task.class);
      assertEquals(
          api.scenario.required("expected").required("output"),
          TodoistClient.JSON.valueToTree(output));
      assertEquals(3, api.sent.get());
    }
  }

  @Test
  void retriesCreateTask() throws Exception {
    try (Fixture api = new Fixture("createTask-readback-503-then-read-again")) {
      CreateTaskFlow.CreateTaskRequest input =
          TodoistClient.JSON.treeToValue(
              api.scenario.required("input"), CreateTaskFlow.CreateTaskRequest.class);
      Task output = read(new CreateTaskFlow(api.client.createTask()), input, Task.class);
      assertEquals(
          api.scenario.required("expected").required("output"),
          TodoistClient.JSON.valueToTree(output));
      assertEquals(3, api.sent.get());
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

        String query =
            (operation.startsWith("list")
                ? "?cursor="
                    + scenario.required("input").required("cursor").asText()
                    + "&limit="
                    + scenario.required("input").required("limit").asInt()
                    + "&project_id="
                    + scenario.required("input").required("projectId").asText()
                : "");
        java.util.concurrent.atomic.AtomicReference<String> commandUuid =
            new java.util.concurrent.atomic.AtomicReference<>();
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
                    || !(exchange.required("path").asText() + query)
                        .equals(request.getRequestURI().toString())
                    || !"application/json".equals(request.getRequestHeaders().getFirst("Accept"))
                    || !"Bearer todoist-test-token-never-persist"
                        .equals(request.getRequestHeaders().getFirst("Authorization"))) {
                  request.sendResponseHeaders(400, -1);
                  return;
                }
                int status =
                    index == 0 && !scenario.has("intermediate")
                        ? 503
                        : exchange.required("status").intValue();
                if (exchange.has("requestBody")
                    && !exchange
                        .required("requestBody")
                        .equals(TodoistClient.JSON.readTree(request.getRequestBody())))
                  throw new IOException("unexpected task body");
                String responseBody = exchange.required("body").asText();
                if (exchange.has("form")) {
                  String encoded =
                      new java.util.Scanner(request.getRequestBody(), "UTF-8")
                          .useDelimiter("\\A")
                          .next();
                  String form = java.net.URLDecoder.decode(encoded, "UTF-8");
                  if (!form.startsWith("commands=")) throw new IOException("missing close command");
                  JsonNode commands = TodoistClient.JSON.readTree(form.substring(9));
                  String uuid = commands.required(0).required("uuid").textValue();
                  commandUuid.compareAndSet(null, uuid);
                  String recordedId = scenario.required("callId").asText();
                  if (!commandUuid.get().equals(uuid)
                      || !TodoistClient.JSON
                          .readTree(
                              exchange.at("/form/commands/0").asText().replace(recordedId, uuid))
                          .equals(commands)) throw new IOException("unexpected close command");
                  responseBody = responseBody.replace(recordedId, uuid);
                }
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
