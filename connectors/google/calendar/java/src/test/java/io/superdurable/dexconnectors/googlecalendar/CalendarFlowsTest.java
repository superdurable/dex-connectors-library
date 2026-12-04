// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.*;
import com.sun.net.httpserver.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

@Tag("dex-dev")
class CalendarFlowsTest {
  private static final String CONNECTION = CalendarExampleOperations.CONNECTION_NAME;

  @Test
  void queriesRetryAndMutationsRecoverTheirWritesOnDex(@TempDir Path cacheDirectory) throws Exception {
    String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
    try (CalendarApi api = new CalendarApi()) {
      CalendarClient calendar = CalendarClient.fromProject(project(api.endpoint()), CONNECTION);
      List<Flow<?>> flows = CalendarWorker.registeredFlows(calendar);
      Registry registry = new Registry(flows);
      Map<Class<?>, Flow<?>> registered = new HashMap<>();
      for (Flow<?> flow : flows) registered.put(flow.getClass(), flow);
      FutureTask<Void> workerTask;
      try (BlobCache cache = BlobCache.open(new BlobCacheConfig(cacheDirectory.toString(), 16L << 20));
          Client client = new Client(registry, cache, new ClientOptions(address));
          Worker worker = new Worker(registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
        workerTask = new FutureTask<>(() -> { worker.start(); return null; });
        new Thread(workerTask, "google-calendar-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        verify(client, ListEventsFlow.class.cast(registered.get(ListEventsFlow.class)), ListEventsFlow.Request.class,
            ListEventsOutput.class, api.expect("listEvents-success"));
        verify(client, GetEventFlow.class.cast(registered.get(GetEventFlow.class)), GetEventFlow.Request.class,
            Event.class, api.expect("getEvent-success"));
        verify(client, QueryFreeBusyFlow.class.cast(registered.get(QueryFreeBusyFlow.class)), QueryFreeBusyFlow.Request.class,
            QueryFreeBusyOutput.class, api.expect("queryFreeBusy-success"));
        verify(client, CreateEventFlow.class.cast(registered.get(CreateEventFlow.class)), CreateEventFlow.Request.class,
            CreateEventOutput.class, api.expect("createEvent-lost-insert-retry"));
        verify(client, UpdateEventFlow.class.cast(registered.get(UpdateEventFlow.class)), UpdateEventFlow.Request.class,
            UpdateEventOutput.class, api.expect("updateEvent-lost-patch-retry"));
      }
      workerTask.get(30, TimeUnit.SECONDS);
      assertEquals(12, api.totalRequests.get());
      assertNull(api.failure.get());
    }
  }

  private static <I> void verify(Client client, Flow<I> flow, Class<I> inputType, Class<?> outputType,
      JsonNode scenario) throws Exception {
    String id = flow.getFlowType() + "-" + UUID.randomUUID();
    client.startFlow(flow, id, CalendarClient.JSON.treeToValue(scenario.required("input"), inputType));
    FlowResult result = client.waitForFlow(id, Duration.ofSeconds(20));
    assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
    assertEquals(scenario.at("/expected/output"), CalendarClient.JSON.valueToTree(result.getSingleOutput(outputType)));
  }

  private static LoadedProject project(String endpoint) throws Exception {
    InMemoryObjectStore objects = new InMemoryObjectStore();
    Scope scope = new Scope("calendar-query", "preview");
    ConnectionStore connections = new ConnectionStore(objects, scope);
    ObjectNode material = CalendarClient.JSON.createObjectNode().put("access_token", "calendar-token");
    connections.replaceCredential(new ConnectionKey("google-calendar", CONNECTION), 0,
        new CredentialMaterial(material, Rfc3339NanoTimestamp.fromInstant(Instant.now().plusSeconds(3600)), "oauth2"));
    ConfigurationStore configuration = new ConfigurationStore(objects, scope);
    configuration.writeConfiguration(0, Configuration.newBuilder(scope, 1)
        .addConnection(new ConnectionConfiguration("google-calendar", CONNECTION, "example", "google",
            CalendarClient.JSON.createObjectNode().put("endpoint", endpoint)))
        .build());
    return ProjectConfigurationLoader.loadProjectFromObjectStore(
        objects, scope, configuration.freezeConfiguration(1), null);
  }

  private static final class CalendarApi implements AutoCloseable {
    private final HttpServer server;
    private final Map<String, JsonNode> scenarios = new HashMap<>();
    private volatile JsonNode expected;
    private final AtomicInteger attempt = new AtomicInteger();
    final AtomicInteger totalRequests = new AtomicInteger();
    final AtomicReference<Throwable> failure = new AtomicReference<>();

    CalendarApi() throws IOException {
      Path fixture = Paths.get(System.getenv().getOrDefault("CONNECTOR_CONFORMANCE_FIXTURE", ConnectorConformanceTest.FIXTURE));
      for (JsonNode scenario : CalendarClient.JSON.readTree(fixture.toFile()).required("scenarios"))
        scenarios.put(scenario.path("name").asText(), scenario);
      server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
      server.createContext("/", this::respond);
      server.start();
    }

    JsonNode expect(String fixtureName) {
      ObjectNode scenario = Objects.requireNonNull(scenarios.get(fixtureName)).deepCopy();
      ArrayNode exchanges = scenario.withArray("exchanges");
      if (exchanges.size() == 1) {
        ObjectNode unavailable = exchanges.get(0).deepCopy();
        exchanges.insert(0, unavailable.put("status", 503));
      }
      expected = exchanges;
      attempt.set(0);
      return scenario;
    }

    String endpoint() {
      return "http://127.0.0.1:" + server.getAddress().getPort() + "/calendar/v3";
    }

    private void respond(HttpExchange exchange) throws IOException {
      try {
        int index = attempt.getAndIncrement();
        totalRequests.incrementAndGet();
        JsonNode recording = expected.path(index);
        assertFalse(recording.isMissingNode(), "extra Calendar provider request");
        assertEquals(recording.path("method").asText(), exchange.getRequestMethod());
        assertEquals("/calendar/v3" + recording.path("path").asText(), exchange.getRequestURI().getPath());
        assertEquals(recording.has("query") ? recording.get("query") : CalendarClient.JSON.createObjectNode(),
            CalendarClient.JSON.valueToTree(query(exchange.getRequestURI().getRawQuery())));
        Iterator<Map.Entry<String, JsonNode>> headers = recording.required("requestHeaders").fields();
        while (headers.hasNext()) {
          Map.Entry<String, JsonNode> header = headers.next();
          assertEquals(header.getValue().get(0).textValue(), exchange.getRequestHeaders().getFirst(header.getKey()));
        }
        if (recording.has("requestBody"))
          assertEquals(recording.get("requestBody"), CalendarClient.JSON.readTree(exchange.getRequestBody()));
        byte[] body = recording.path("body").asText().getBytes(StandardCharsets.UTF_8);
        // A 503 after dispatch exercises the same read-before-write recovery as a lost response.
        exchange.sendResponseHeaders(recording.path("status").asInt(503), body.length);
        exchange.getResponseBody().write(body);
      } catch (AssertionError | RuntimeException error) {
        failure.compareAndSet(null, error);
        exchange.sendResponseHeaders(400, -1);
      } finally {
        exchange.close();
      }
    }

    private static Map<String, List<String>> query(String wire) throws IOException {
      Map<String, List<String>> parsed = new HashMap<>();
      if (wire != null) {
        for (String pair : wire.split("&")) {
          String[] field = pair.split("=", 2);
          parsed.computeIfAbsent(URLDecoder.decode(field[0], "UTF-8"), key -> new ArrayList<>())
              .add(URLDecoder.decode(field[1], "UTF-8"));
        }
      }
      return parsed;
    }

    @Override
    public void close() {
      server.stop(0);
    }
  }
}
