// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dada;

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
class QueryOrderStatusFlowTest {

  @TempDir Path directory;

  @org.junit.jupiter.params.ParameterizedTest
  @org.junit.jupiter.params.provider.ValueSource(booleans = {false, true})
  void retriesQueryOrderStatus(boolean useWorkerEnvironment) throws Exception {
    try (Fixture api = new Fixture("queryOrderStatus", useWorkerEnvironment)) {
      OrderStatus page =
          read(
              new QueryOrderStatusFlow(api.client.queryOrderStatus()),
              new QueryOrderStatusFlow.QueryOrderStatusRequest(
                  api.scenario.path("input").path("orderID").asText()),
              OrderStatus.class);
      assertEquals(
          api.scenario.path("expected").path("output"),
          new ObjectMapper().readTree(new ObjectMapper().writeValueAsBytes(page)));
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
        new Thread(serving, "dada-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        String flowId = "dada-" + UUID.randomUUID();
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
    final java.util.concurrent.atomic.AtomicInteger sent =
        new java.util.concurrent.atomic.AtomicInteger();
    final com.sun.net.httpserver.HttpServer server;
    final DadaClient client;

    final JsonNode scenario;

    Fixture(String operation, boolean useWorkerEnvironment) throws Exception {
      String path =
          System.getenv()
              .getOrDefault(
                  "CONNECTOR_CONFORMANCE_FIXTURE",
                  "../../../conformance/connectors/dada/scenarios.json");
      JsonNode recorded = new ObjectMapper().readTree(Paths.get(path).toFile()).path("scenarios");
      scenario =
          java.util.stream.StreamSupport.stream(recorded.spliterator(), false)
              .filter(s -> s.path("name").asText().equals(operation + "-success"))
              .findFirst()
              .get();
      server =
          com.sun.net.httpserver.HttpServer.create(
              new java.net.InetSocketAddress("127.0.0.1", 0), 0);
      String origin = "http://127.0.0.1:" + server.getAddress().getPort();
      if (useWorkerEnvironment) {
        Map<String, String> environment = new HashMap<>();
        environment.put("DADA_BASE_URL", origin);
        environment.put("DADA_SOURCE_ID", "73753");
        environment.put("DADA_APP_KEY", "123456");
        environment.put("DADA_APP_SECRET", "abcdefg123");
        client = DadaWorker.clientFromEnvironment(environment);
      } else {
        client = DadaClient.fromProject(exampleProject(origin), "dada");
      }
      server.createContext("/", this::answer);
      server.start();
    }

    void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
      try {
        JsonNode recorded = scenario.path("exchanges").get(0);
        assertEquals("POST", exchange.getRequestMethod());
        assertEquals(recorded.path("path").asText(), exchange.getRequestURI().toString());
        assertEquals(
            "application/json; charset=utf-8",
            exchange.getRequestHeaders().getFirst("Content-Type"));
        java.io.ByteArrayOutputStream buffer = new java.io.ByteArrayOutputStream();
        byte[] chunk = new byte[1024];
        int count;
        while ((count = exchange.getRequestBody().read(chunk)) != -1) buffer.write(chunk, 0, count);
        ObjectMapper json = new ObjectMapper();
        ObjectNode envelope = (ObjectNode) json.readTree(buffer.toByteArray());
        JsonNode recordedBody = recorded.get("requestBody");
        String time = envelope.path("timestamp").asText();
        assertTrue(Math.abs(java.time.Instant.now().getEpochSecond() - Long.parseLong(time)) < 60);
        Map<String, String> signed = new TreeMap<>();
        envelope
            .fields()
            .forEachRemaining(entry -> {
              if (!"signature".equals(entry.getKey()))
                signed.put(entry.getKey(), entry.getValue().asText());
            });
        StringBuilder message = new StringBuilder("abcdefg123");
        signed.forEach((name, value) -> message.append(name).append(value));
        message.append("abcdefg123");
        try {
          byte[] digest =
              java.security.MessageDigest.getInstance("MD5")
                  .digest(message.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8));
          assertEquals(
              String.format("%032X", new java.math.BigInteger(1, digest)),
              envelope.path("signature").asText());
        } catch (java.security.NoSuchAlgorithmException impossible) {
          throw new AssertionError(impossible);
        }
        for (String field : Arrays.asList("timestamp", "signature"))
          envelope.set(field, recordedBody.get(field));
        assertEquals(recordedBody, envelope);
        int status = sent.incrementAndGet() == 1 ? 503 : 200;
        String body = scenario.path("exchanges").get(0).path("body").asText();
        byte[] bytes = body.getBytes(java.nio.charset.StandardCharsets.UTF_8);
        if (recorded.path("headers").has("Link"))
          exchange.getResponseHeaders().add("Link", recorded.path("headers").get("Link").asText());
        exchange.sendResponseHeaders(status, bytes.length);
        exchange.getResponseBody().write(bytes);
      } finally {
        exchange.close();
      }
    }

    public void close() {
      server.stop(0);
    }
  }

  static LoadedProject exampleProject(String origin) throws IOException {
    InMemoryObjectStore objects = new InMemoryObjectStore();
    Scope scope = new Scope("dada-directory", "preview");
    ObjectMapper json = new ObjectMapper();
    ObjectNode credentials =
        json.createObjectNode()
            .put("sourceID", "73753")
            .put("appKey", "123456")
            .put("appSecret", "abcdefg123");
    ConnectionStore connections = new ConnectionStore(objects, scope);
    connections.replaceCredential(
        new ConnectionKey("dada", "dada"), 0, new CredentialMaterial(credentials, null, "apiKey"));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ConnectionConfiguration entry =
        new ConnectionConfiguration(
            "dada",
            "dada",
            "github.com/superdurable/dex-connectors-library/connectors/dada/go",
            "dada",
            json.createObjectNode()
                .put("baseUrl", origin)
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
