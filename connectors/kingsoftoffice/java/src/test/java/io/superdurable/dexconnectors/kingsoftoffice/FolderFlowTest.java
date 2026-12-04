// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftoffice;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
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
class FolderFlowTest {

  @TempDir Path directory;

  @Test
  void retriesWithCachedTokenAndRefreshesAfterRotation() throws Exception {
    try (Fixture api = new Fixture()) {
      ListFolderFilesFlow.ListFolderFilesRequest input =
          WpsClient.JSON.treeToValue(
              api.scenario.required("input"), ListFolderFilesFlow.ListFolderFilesRequest.class);
      for (int run = 1; run <= 2; run++) {
        ListFolderFilesOutput output =
            read(
                new ListFolderFilesFlow(api.client.listFolderFiles()),
                input,
                ListFolderFilesOutput.class);
        assertEquals(
            api.scenario.required("expected").required("output"),
            WpsClient.JSON.readTree(WpsClient.JSON.writeValueAsBytes(output)));
        assertEquals(run, api.tokenCalls.get());
        assertEquals(run + 1, api.folderCalls.get());
        if (run == 1)
          api.project
              .getConnections()
              .replaceCredential(
                  new ConnectionKey("kingsoftoffice", "kingsoftoffice"),
                  1,
                  material("rotated-key"));
      }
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
        new Thread(serving, "kingsoftoffice-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        String flowId = "kingsoftoffice-" + UUID.randomUUID();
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
    final java.util.concurrent.atomic.AtomicInteger tokenCalls =
        new java.util.concurrent.atomic.AtomicInteger();
    final java.util.concurrent.atomic.AtomicInteger folderCalls =
        new java.util.concurrent.atomic.AtomicInteger();
    final JsonNode scenario;
    final WpsClient client;
    final LoadedProject project;

    Fixture() throws Exception {
      String path =
          System.getenv()
              .getOrDefault(
                  "CONNECTOR_CONFORMANCE_FIXTURE",
                  "../../../conformance/connectors/kingsoftoffice/scenarios.json");
      JsonNode cases = WpsClient.JSON.readTree(Paths.get(path).toFile()).required("scenarios");
      scenario =
          java.util.stream.StreamSupport.stream(cases.spliterator(), false)
              .filter(c -> c.path("name").asText().equals("listFolderFiles-success"))
              .findFirst()
              .get();
      server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
      try {
        project = exampleProject("http://127.0.0.1:" + server.getAddress().getPort());
        client = WpsClient.fromProject(project, "kingsoftoffice");
        server.createContext(
            "/",
            request -> {
              try {
                int status = 200;
                String uri = request.getRequestURI().toString(), body;
                if ("/oauth2/token".equals(uri)) {
                  int number = tokenCalls.incrementAndGet();
                  String key = number == 1 ? "sk098765" : "rotated-key";
                  String form =
                      new Scanner(request.getRequestBody(), "UTF-8").useDelimiter("\\A").next();
                  if (!"POST".equals(request.getRequestMethod())
                      || !form.equals(
                          "client_id=AK123456&client_secret="
                              + key
                              + "&grant_type=client_credentials")
                      || request.getRequestHeaders().getFirst("Authorization") != null) {
                    request.sendResponseHeaders(400, -1);
                    return;
                  }
                  body =
                      "{\"access_token\":\"test-token-"
                          + number
                          + "\",\"expires_in\":7200,\"token_type\":\"bearer\"}";
                } else {
                  int number = tokenCalls.get();
                  String key = number == 1 ? "sk098765" : "rotated-key";
                  String date = request.getRequestHeaders().getFirst("X-Kso-Date");
                  if (!"GET".equals(request.getRequestMethod())
                      || !uri.equals(
                          "/v7/drives/drive-1/files/0/children?page_size=100&page_token=cursor")
                      || !("Bearer test-token-" + number)
                          .equals(request.getRequestHeaders().getFirst("Authorization"))
                      || date == null
                      || !ListFolderFilesQuery.signature(
                              new WpsCredentials(
                                  "AK123456",
                                  new io.superdurable.dexconnectors.sdk.SecretString(key)),
                              uri,
                              date)
                          .equals(request.getRequestHeaders().getFirst("X-Kso-Authorization"))) {
                    request.sendResponseHeaders(400, -1);
                    return;
                  }
                  status = folderCalls.incrementAndGet() == 1 ? 503 : 200;
                  body = scenario.at("/exchanges/1/body").textValue();
                }
                byte[] bytes = body.getBytes(java.nio.charset.StandardCharsets.UTF_8);
                request.sendResponseHeaders(status, bytes.length);
                request.getResponseBody().write(bytes);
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
    Scope scope = new Scope("kingsoftoffice-directory", "preview");
    ObjectMapper json = new ObjectMapper();
    ConnectionStore connections = new ConnectionStore(objects, scope);
    connections.replaceCredential(
        new ConnectionKey("kingsoftoffice", "kingsoftoffice"), 0, material("sk098765"));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ConnectionConfiguration entry =
        new ConnectionConfiguration(
            "kingsoftoffice",
            "kingsoftoffice",
            "github.com/superdurable/dex-connectors-library/connectors/kingsoftoffice/go",
            "kingsoftoffice",
            json.createObjectNode()
                .put("baseUrl", baseUrl)
                .put("timeout", 0)
                .put("requestSigningEnabled", true)
                .put("pageSize", 100)
                .put("maxResponseBytes", 0));
    Configuration written =
        configs
            .writeConfiguration(0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
            .getConfiguration();
    return ProjectConfigurationLoader.loadProjectFromObjectStore(
        objects, scope, configs.freezeConfiguration(written.getRevision()), null);
  }

  static CredentialMaterial material(String key) {
    return new CredentialMaterial(
        WpsClient.JSON.createObjectNode().put("app_id", "AK123456").put("app_key", key),
        null,
        "apiKey");
  }
}
