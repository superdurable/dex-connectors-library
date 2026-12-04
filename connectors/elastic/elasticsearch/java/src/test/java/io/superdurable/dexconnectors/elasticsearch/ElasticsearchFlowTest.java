// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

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
class ElasticsearchFlowTest {

  @TempDir Path directory;

  @Test
  void retriesAllOperationsWithTheProjectConnection() throws Exception {
    JsonNode scenarios =
        ElasticsearchClient.JSON
            .readTree(
                Paths.get(
                        System.getenv()
                            .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../../conformance/connectors/elastic/elasticsearch/scenarios.json"))
                    .toFile())
            .required("scenarios");
    Map<String, JsonNode> cases = new HashMap<>(), exchanges = new HashMap<>();
    for (JsonNode scenario : scenarios) {
      if (!Arrays.asList(
              "createIndex-present",
              "deleteIndex-absent",
              "getIndex-found",
              "listIndices-found",
              "updateDocument-updated",
              "createDocument-created",
              "indexDocument-indexed",
              "deleteDocument-absent",
              "getDocument-found",
              "searchDocuments-found")
          .contains(scenario.required("name").asText())) continue;
      cases.put(scenario.required("operation").asText(), scenario);
      JsonNode exchange = scenario.required("exchanges").get(0);
      exchanges.put(
          exchange.required("method").asText() + " " + exchange.required("path").asText(),
          exchange);
    }
    Map<String, List<String>> bodies = new java.util.concurrent.ConcurrentHashMap<>();
    com.sun.net.httpserver.HttpServer server =
        com.sun.net.httpserver.HttpServer.create(new java.net.InetSocketAddress("127.0.0.1", 0), 0);
    server.createContext(
        "/",
        request -> {
          try {
            String path = request.getRequestMethod() + " " + request.getRequestURI().getPath();
            JsonNode fixture = exchanges.get(path);
            if (fixture == null
                || !request.getRequestMethod().equals(fixture.get("method").asText())
                || !fixture
                    .at("/requestHeaders/Authorization/0")
                    .asText()
                    .equals(request.getRequestHeaders().getFirst("Authorization"))) {
              request.sendResponseHeaders(401, -1);
              return;
            }
            byte[] input = readBody(request.getRequestBody());
            List<String> attempts = bodies.computeIfAbsent(path, ignored -> new ArrayList<>());
            attempts.add(new String(input, java.nio.charset.StandardCharsets.UTF_8));
            if (attempts.size() == 1) {
              request.sendResponseHeaders(503, -1);
              return;
            }
            byte[] payload =
                fixture.required("body").asText().getBytes(java.nio.charset.StandardCharsets.UTF_8);
            request.sendResponseHeaders(fixture.required("status").intValue(), payload.length);
            request.getResponseBody().write(payload);
          } finally {
            request.close();
          }
        });
    server.start();
    try {
      ElasticsearchClient provider =
          ElasticsearchClient.fromProject(
              exampleProject("http://127.0.0.1:" + server.getAddress().getPort()), "elasticsearch");
      verify(
          cases.get("updateDocument"),
          new UpdateDocumentFlow(provider.updateDocument()),
          UpdateDocumentFlow.Request.class,
          IndexedDocument.class);
      verify(
          cases.get("createDocument"),
          new CreateDocumentFlow(provider.createDocument()),
          CreateDocumentFlow.Request.class,
          IndexedDocument.class);
      verify(
          cases.get("indexDocument"),
          new IndexDocumentFlow(provider.indexDocument()),
          IndexDocumentFlow.Request.class,
          IndexedDocument.class);
      verify(
          cases.get("createIndex"),
          new CreateIndexFlow(provider.createIndex()),
          CreateIndexFlow.Request.class,
          IndexResult.class);
      verify(
          cases.get("deleteIndex"),
          new DeleteIndexFlow(provider.deleteIndex()),
          DeleteIndexFlow.Request.class,
          IndexResult.class);
      verify(
          cases.get("deleteDocument"),
          new DeleteDocumentFlow(provider.deleteDocument()),
          DeleteDocumentFlow.Request.class,
          DeletedDocument.class);
      verify(
          cases.get("getIndex"),
          new GetIndexFlow(provider.getIndex()),
          GetIndexFlow.Request.class,
          IndexDetails.class);
      verify(
          cases.get("listIndices"),
          new ListIndicesFlow(provider.listIndices()),
          ListIndicesFlow.Request.class,
          IndexList.class);
      verify(
          cases.get("getDocument"),
          new GetDocumentFlow(provider.getDocument()),
          GetDocumentFlow.Request.class,
          RetrievedDocument.class);
      verify(
          cases.get("searchDocuments"),
          new SearchDocumentsFlow(provider.searchDocuments()),
          SearchDocumentsFlow.Request.class,
          SearchPage.class);
      assertEquals(10, bodies.size());
      for (List<String> attempts : bodies.values()) {
        assertEquals(2, attempts.size());
        assertEquals(attempts.get(0), attempts.get(1));
      }
      assertEquals(
          cases.get("indexDocument").at("/input/source"),
          ElasticsearchClient.JSON.readTree(bodies.get("PUT /products/_doc/sku-42").get(0)));
    } finally {
      server.stop(0);
    }
  }

  private static byte[] readBody(java.io.InputStream in) throws IOException {
    java.io.ByteArrayOutputStream bytes = new java.io.ByteArrayOutputStream();
    byte[] buffer = new byte[8192];
    int count;
    while ((count = in.read(buffer)) != -1) bytes.write(buffer, 0, count);
    return bytes.toByteArray();
  }

  private <I, O> void verify(
      JsonNode scenario, Flow<I> flow, Class<I> inputType, Class<O> outputType) throws Exception {
    O value =
        read(
            flow,
            ElasticsearchClient.JSON.treeToValue(scenario.required("input"), inputType),
            outputType);
    assertEquals(
        scenario.at("/expected/output"),
        ElasticsearchClient.JSON.readTree(ElasticsearchClient.JSON.writeValueAsBytes(value)));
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
        new Thread(serving, "elasticsearch-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        String flowId = "elasticsearch-" + UUID.randomUUID();
        client.startFlow(flow, flowId, input);
        FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        value = result.getSingleOutput(output);
      }
      serving.get(30, TimeUnit.SECONDS);
      return value;
    }
  }

  static LoadedProject exampleProject(String origin) throws IOException {
    InMemoryObjectStore objects = new InMemoryObjectStore();
    Scope scope = new Scope("elasticsearch-directory", "preview");
    ObjectMapper json = new ObjectMapper();
    ObjectNode credentials =
        json.createObjectNode().put("username", "dex_reader").put("password", "fake-password");
    ConnectionStore connections = new ConnectionStore(objects, scope);
    connections.replaceCredential(
        new ConnectionKey("elasticsearch", "elasticsearch"),
        0,
        new CredentialMaterial(credentials, null, "api_key"));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ConnectionConfiguration entry =
        new ConnectionConfiguration(
            "elasticsearch",
            "elasticsearch",
            "github.com/superdurable/dex-connectors-library/connectors/elastic/elasticsearch/go",
            "elasticsearch",
            json.createObjectNode()
                .put("clusterUrl", origin)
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
