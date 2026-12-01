// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googledocs;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;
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
class DocumentFlowsTest {
  private static final ObjectMapper JSON = new ObjectMapper();

  @Test
  void registeredResourceFlowsUseTheConfiguredOrigin(@TempDir Path cacheDirectory)
      throws Exception {
    String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
    try (ResourceApi api = new ResourceApi()) {
      LoadedProject project = project(api.origin());
      List<Flow<?>> registered =
          DocsWorker.registeredFlows(DocsClient.fromProject(project, "google-docs-policies"));
      Map<Class<?>, Flow<?>> flows = new HashMap<>();
      for (Flow<?> flow : registered) flows.put(flow.getClass(), flow);
      Registry registry = new Registry(registered);
      FutureTask<Void> serving;
      try (BlobCache cache =
              BlobCache.open(new BlobCacheConfig(cacheDirectory.toString(), 16L << 20));
          Client client = new Client(registry, cache, new ClientOptions(address));
          Worker worker =
              new Worker(
                  registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
        serving =
            new FutureTask<>(
                () -> {
                  worker.start();
                  return null;
                });
        new Thread(serving, "google-docs-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        verify(
            client,
            GetDocumentTextFlow.class.cast(flows.get(GetDocumentTextFlow.class)),
            GetDocumentTextInput.class,
            GetDocumentTextOutput.class,
            api.select("getDocumentText"));
        verify(
            client,
            AppendTextFlow.class.cast(flows.get(AppendTextFlow.class)),
            AppendTextInput.class,
            DocumentEditOutput.class,
            api.select("appendText"));
        verify(
            client,
            ReplaceDocumentTextFlow.class.cast(flows.get(ReplaceDocumentTextFlow.class)),
            ReplaceDocumentTextInput.class,
            DocumentEditOutput.class,
            api.select("replaceDocumentText"));
        verify(
            client,
            CreateDocumentFlow.class.cast(flows.get(CreateDocumentFlow.class)),
            CreateDocumentInput.class,
            CreateDocumentOutput.class,
            api.select("createDocument"));
      }
      serving.get(30, TimeUnit.SECONDS);
      assertEquals(10, api.requests.get());
      assertNull(api.unexpected.get());
    }
  }

  private static <I> void verify(
      Client client, Flow<I> flow, Class<I> input, Class<?> output, JsonNode scenario)
      throws Exception {
    String id = flow.getFlowType() + "-" + UUID.randomUUID();
    client.startFlow(flow, id, JSON.treeToValue(scenario.required("input"), input));
    FlowResult result = client.waitForFlow(id, Duration.ofSeconds(30));
    assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
    assertEquals(
        scenario.required("expected").required("output"),
        JSON.readTree(JSON.writeValueAsBytes(result.getSingleOutput(output))));
  }

  private static LoadedProject project(String origin) throws Exception {
    InMemoryObjectStore objects = new InMemoryObjectStore();
    Scope scope = new Scope("resource-reads", "preview");
    ConnectionStore connections = new ConnectionStore(objects, scope);
    ObjectNode material =
        JSON.createObjectNode()
            .put("oauth_client_id", "synthetic-client-id")
            .put("oauth_client_secret", "synthetic-secret")
            .put("access_token", "docs-token-SENTINEL")
            .put("refresh_token", "test-refresh-token");
    connections.replaceCredential(
        new ConnectionKey("google-docs", "google-docs-policies"),
        0,
        new CredentialMaterial(
            material, Rfc3339NanoTimestamp.fromInstant(Instant.now().plusSeconds(3600)), "oauth2"));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ObjectNode settings =
        JSON.createObjectNode().put("docsEndpoint", origin).put("driveEndpoint", origin);
    configs.writeConfiguration(
        0,
        Configuration.newBuilder(scope, 1)
            .addConnection(
                new ConnectionConfiguration(
                    "google-docs", "google-docs-policies", "example", "google", settings))
            .build());
    return ProjectConfigurationLoader.loadProjectFromObjectStore(
        objects, scope, configs.freezeConfiguration(1), null);
  }

  private static final class ResourceApi implements AutoCloseable {
    final Map<String, JsonNode> scenarios = new HashMap<>();
    volatile JsonNode expected;
    String driveKey;
    final AtomicInteger attempt = new AtomicInteger();
    final AtomicInteger requests = new AtomicInteger();
    final AtomicReference<String> unexpected = new AtomicReference<>();
    final HttpServer server;

    ResourceApi() throws Exception {
      Path fixture =
          Paths.get(
              System.getenv()
                  .getOrDefault(
                      "CONNECTOR_CONFORMANCE_FIXTURE",
                      "../../../../conformance/connectors/google/docs/scenarios.json"));
      for (JsonNode scenario : JSON.readTree(fixture.toFile()).required("scenarios")) {
        String name = scenario.required("operation").asText();
        if (Arrays.asList("get_read", "append_appended", "replace_replaced", "create_created")
            .contains(scenario.path("name").asText())) scenarios.put(name, scenario);
      }
      assertEquals(4, scenarios.size());
      server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
      server.createContext("/", this::respond);
      server.start();
    }

    JsonNode select(String operation) throws IOException {
      ObjectNode scenario = scenarios.get(operation).deepCopy();
      com.fasterxml.jackson.databind.node.ArrayNode sequence = scenario.withArray("exchanges");
      ObjectNode first = (ObjectNode) sequence.get(0);
      if (operation.equals("getDocumentText")) {
        sequence.insert(0, first.deepCopy().put("status", 503));
      } else if (operation.equals("appendText")) {
        // Google applied the append, but the reply was truncated in transit.
        ((ObjectNode) sequence.get(1)).put("body", "{");
        ObjectNode reread = first.deepCopy();
        ObjectNode doc = (ObjectNode) JSON.readTree(reread.path("body").asText());
        doc.put("revisionId", "rev-2");
        ObjectNode paragraph = (ObjectNode) doc.at("/tabs/0/documentTab/body/content/1");
        String text =
            paragraph.at("/paragraph/elements/0/textRun/content").asText()
                + scenario.at("/input/text").asText()
                + "\n";
        ((ObjectNode) paragraph.at("/paragraph/elements/0/textRun")).put("content", text);
        paragraph.put("endIndex", 1 + text.length());
        sequence.add(reread.put("body", doc.toString()));
        ((ObjectNode) scenario.at("/expected/output")).put("wasAlreadyApplied", true);
      }
      if (operation.equals("createDocument")) {
        // Drive accepted a metadata-only create. Lookup confirms it after a truncated reply.
        ((ObjectNode) scenario.path("input")).put("initialText", "");
        ObjectNode write = (ObjectNode) sequence.get(1);
        ObjectNode stored = (ObjectNode) JSON.readTree(write.path("body").asText());
        ObjectNode confirmation = first.deepCopy();
        ObjectNode list = JSON.createObjectNode();
        list.putArray("files").add(stored);
        sequence.add(confirmation.put("body", list.toString()));
        write.put("path", "/drive/v3/files").put("body", "{");
        ((ObjectNode) write.path("query")).remove("uploadType");
        ((ObjectNode) write.path("requestHeaders"))
            .putArray("Content-Type")
            .add("application/json; charset=UTF-8");
        ObjectNode metadata =
            (ObjectNode)
                JSON.readTree(
                    Base64.getDecoder()
                        .decode(write.at("/requestBody/$multipart/0/bodyBase64").asText()));
        write.set("requestBody", metadata);
        driveKey = null;
      }
      attempt.set(0);
      expected = sequence;
      return scenario;
    }

    String origin() {
      return "http://127.0.0.1:" + server.getAddress().getPort();
    }

    void respond(HttpExchange request) throws IOException {
      String path = request.getRequestURI().getPath();
      JsonNode response = expected.path(attempt.getAndIncrement());
      requests.incrementAndGet();
      boolean valid =
          response != null
              && !response.isMissingNode()
              && path.equals(response.required("path").asText())
              && request.getRequestMethod().equals(response.path("method").asText());
      Map<String, List<String>> query = new HashMap<>();
      String wire = request.getRequestURI().getRawQuery();
      if (wire != null)
        for (String pair : wire.split("&")) {
          String[] kv = pair.split("=", 2);
          query
              .computeIfAbsent(URLDecoder.decode(kv[0], "UTF-8"), k -> new ArrayList<>())
              .add(URLDecoder.decode(kv[1], "UTF-8"));
        }
      if (path.equals("/drive/v3/files") && query.containsKey("q")) {
        String expr = query.get("q").get(0);
        java.util.regex.Matcher match =
            java.util.regex.Pattern.compile(
                    "appProperties has \\{ key='dexIdempotencyKey' and value='([0-9A-Fa-f-]{36})'"
                        + " \\}")
                .matcher(expr);
        if (match.matches()) {
          String key = match.group(1);
          if (driveKey == null) driveKey = key;
          valid &= driveKey.equals(key);
          ((ObjectNode) response.path("query"))
              .putArray("q")
              .add("appProperties has { key='dexIdempotencyKey' and value='" + driveKey + "' }");
        } else valid = false;
      }
      if (response.at("/requestBody/appProperties").isObject())
        ((ObjectNode) response.at("/requestBody/appProperties")).put("dexIdempotencyKey", driveKey);
      valid &=
          JSON.valueToTree(query)
              .equals(response.has("query") ? response.get("query") : JSON.createObjectNode());
      if (valid) {
        java.util.Iterator<Map.Entry<String, JsonNode>> headers =
            response.required("requestHeaders").fields();
        while (headers.hasNext()) {
          Map.Entry<String, JsonNode> header = headers.next();
          valid &=
              header
                  .getValue()
                  .get(0)
                  .asText()
                  .equals(request.getRequestHeaders().getFirst(header.getKey()));
        }
        JsonNode actual = JSON.readTree(request.getRequestBody());
        valid &=
            response.has("requestBody")
                ? response.required("requestBody").equals(actual)
                : actual == null || actual.isMissingNode();
      }
      if (!valid) unexpected.set(path);
      int status = valid ? response.required("status").asInt() : 400;
      byte[] bytes =
          (status == 200 || status == 201)
              ? response.path("body").asText("").getBytes(StandardCharsets.UTF_8)
              : new byte[0];
      try {
        request.sendResponseHeaders(status, status == 204 ? -1 : bytes.length);
        if (bytes.length > 0) request.getResponseBody().write(bytes);
      } finally {
        request.close();
      }
    }

    public void close() {
      server.stop(0);
    }
  }
}
