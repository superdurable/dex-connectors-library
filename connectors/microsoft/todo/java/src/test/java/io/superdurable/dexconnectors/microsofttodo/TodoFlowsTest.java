// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

@Tag("dex-dev")
class TodoFlowsTest {
  private static final String CONNECTION = TodoExampleOperations.CONNECTION_NAME;

  @Test
  void allSixReadsRetryOnDex(@TempDir Path cacheDirectory) throws Exception {
    String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
    RecordedGraph api = new RecordedGraph();
    TodoClient provider = new TodoClient(0, call -> {
      assertEquals(CONNECTION, call.getConnection().getName());
      return new TodoCredentials(new SecretString("sample-access-token"),
          new SecretString("sample-refresh-token"), "sample-client-id", new SecretString("sample-client-secret"));
    }, api, api);
    List<Flow<?>> flows = TodoWorker.registeredFlows(provider);
    Registry registry = new Registry(flows);
    Map<Class<?>, Flow<?>> registered = new HashMap<>();
    for (Flow<?> flow : flows) registered.put(flow.getClass(), flow);
    FutureTask<Void> workerTask;
    try (BlobCache cache = BlobCache.open(new BlobCacheConfig(cacheDirectory.toString(), 16L << 20));
        Client client = new Client(registry, cache, new ClientOptions(address));
        Worker worker = new Worker(registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
      workerTask = new FutureTask<>(() -> { worker.start(); return null; });
      new Thread(workerTask, "microsoft-todo-worker").start();
      worker.waitPullRegistered(Duration.ofSeconds(30));
      verify(client, ListTaskListsFlow.class.cast(registered.get(ListTaskListsFlow.class)), ListTaskListsFlow.Request.class,
          TaskListsPage.class, api.expect("listTaskLists-listed"));
      verify(client, ListTasksFlow.class.cast(registered.get(ListTasksFlow.class)), ListTasksFlow.Request.class,
          TasksPage.class, api.expect("listTasks-listed"));
      verify(client, GetTaskListFlow.class.cast(registered.get(GetTaskListFlow.class)), GetTaskListFlow.Request.class,
          TaskList.class, api.expect("getTaskList-retrieved"));
      verify(client, GetTaskFlow.class.cast(registered.get(GetTaskFlow.class)), GetTaskFlow.Request.class,
          Task.class, api.expect("getTask-retrieved"));
      verify(client, ListLinkedResourcesFlow.class.cast(registered.get(ListLinkedResourcesFlow.class)), ListLinkedResourcesFlow.Request.class,
          LinkedResourcesPage.class, api.expect("listLinkedResources-listed"));
      verify(client, GetLinkedResourceFlow.class.cast(registered.get(GetLinkedResourceFlow.class)), GetLinkedResourceFlow.Request.class,
          LinkedResource.class, api.expect("getLinkedResource-retrieved"));
    }
    workerTask.get(30, TimeUnit.SECONDS);
    assertEquals(12, api.totalRequests.get());
  }

  private static <I> void verify(Client client, Flow<I> flow, Class<I> inputType, Class<?> outputType,
      JsonNode scenario) throws Exception {
    String id = flow.getFlowType() + "-" + UUID.randomUUID();
    client.startFlow(flow, id, TodoClient.JSON.treeToValue(scenario.required("input"), inputType));
    FlowResult result = client.waitForFlow(id, Duration.ofSeconds(20));
    assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
    assertEquals(scenario.at("/expected/output"), TodoClient.JSON.valueToTree(result.getSingleOutput(outputType)));
  }

  private static final class RecordedGraph implements ProviderHttpTransport {
    private final Map<String, JsonNode> scenarios = new HashMap<>();
    private volatile JsonNode expected;
    private final AtomicInteger attempt = new AtomicInteger();
    final AtomicInteger totalRequests = new AtomicInteger();

    RecordedGraph() throws IOException {
      Path fixture = Paths.get(System.getenv().getOrDefault("CONNECTOR_CONFORMANCE_FIXTURE", ConnectorConformanceTest.FIXTURE));
      for (JsonNode scenario : TodoClient.JSON.readTree(fixture.toFile()).required("scenarios"))
        scenarios.put(scenario.path("name").asText(), scenario);
    }

    JsonNode expect(String fixtureName) {
      JsonNode scenario = Objects.requireNonNull(scenarios.get(fixtureName));
      expected = scenario.at("/exchanges/0");
      attempt.set(0);
      return scenario;
    }

    @Override
    public ProviderHttpResponse send(ProviderHttpRequest request) {
      int index = attempt.getAndIncrement();
      totalRequests.incrementAndGet();
      assertTrue(index < 2, "unexpected extra Graph request");
      JsonNode recording = expected;
      assertEquals(recording.path("method").asText(), request.getMethod());
      assertEquals("https://graph.microsoft.com/v1.0" + recording.path("path").asText(), request.getUrl());
      Map<String, List<String>> headers = new LinkedHashMap<>();
      request.getHeaders().forEach((key, value) -> headers.put(key, Collections.singletonList(value)));
      assertEquals(recording.path("requestHeaders"), TodoClient.JSON.valueToTree(headers));
      byte[] body = recording.path("body").asText().getBytes(StandardCharsets.UTF_8);
      return ProviderHttpResponse.buffered(index == 0 ? 503 : recording.path("status").asInt(),
          ProviderHttpHeaders.EMPTY, body);
    }
  }
}
