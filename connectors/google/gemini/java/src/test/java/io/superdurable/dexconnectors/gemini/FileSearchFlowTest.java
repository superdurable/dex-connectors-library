// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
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
class FileSearchFlowTest {

  @TempDir Path directory;

  @Test
  void listAndGetRetryLookupOn503() throws Exception {
    java.util.concurrent.atomic.AtomicInteger attempts =
        new java.util.concurrent.atomic.AtomicInteger();
    GeminiClient provider =
        GeminiClient.fromProject(
            exampleProject("https://generativelanguage.googleapis.com/v1beta"),
            "gemini-api",
            request -> {
              int attempt = attempts.incrementAndGet();
              assertEquals("GET", request.getMethod());
              assertEquals("test-secret-access-key", request.getHeaders().get("X-Goog-Api-Key"));
              String store = "{\"name\":\"fileSearchStores/manuals\",\"displayName\":\"Manuals\"}";
              String path =
                  attempt == 1 ? "/fileSearchStores?pageSize=1" : "/fileSearchStores/manuals";
              assertEquals(
                  "https://generativelanguage.googleapis.com/v1beta" + path, request.getUrl());
              return io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse.buffered(
                  attempt == 2 ? 503 : 200,
                  null,
                  (attempt == 1 ? "{\"fileSearchStores\":[" + store + "]}" : store)
                      .getBytes(java.nio.charset.StandardCharsets.UTF_8));
            });
    FileSearchStoresPage page =
        read(
            new ListFileSearchStoresFlow(provider),
            new ListFileSearchStoresInput(1, ""),
            FileSearchStoresPage.class);
    FileSearchStore store =
        read(
            new GetFileSearchStoreFlow(provider),
            new GetFileSearchStoreInput(page.fileSearchStores.get(0).name),
            FileSearchStore.class);
    assertEquals("Manuals", store.displayName);
    assertEquals(3, attempts.get());
  }

  @Test
  void createsOneStoreThenRetriesDeletion() throws Exception {
    java.util.concurrent.atomic.AtomicInteger calls =
        new java.util.concurrent.atomic.AtomicInteger();
    GeminiClient provider =
        GeminiClient.fromProject(
            exampleProject("https://generativelanguage.googleapis.com/v1beta"),
            "gemini-api",
            request -> {
              int attempt = calls.incrementAndGet();
              assertEquals("test-secret-access-key", request.getHeaders().get("X-Goog-Api-Key"));
              boolean create = attempt <= 2;
              assertEquals(create ? "POST" : "DELETE", request.getMethod());
              String path = create ? "/fileSearchStores" : "/fileSearchStores/temp";
              assertEquals(
                  "https://generativelanguage.googleapis.com/v1beta" + path, request.getUrl());
              if (create)
                assertEquals(
                    GeminiClient.JSON.createObjectNode().put("displayName", "Temporary"),
                    GeminiClient.JSON.readTree(request.getBody()));
              else assertNull(request.getBody());
              int status = (attempt == 1 || attempt == 3) ? 503 : (create ? 201 : 204);
              return io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse.buffered(
                  status,
                  null,
                  (status == 201
                          ? "{\"name\":\"fileSearchStores/temp\",\"displayName\":\"Temporary\"}"
                          : "")
                      .getBytes(java.nio.charset.StandardCharsets.UTF_8));
            });
    DeleteFileSearchStoreOutput result =
        read(
            new TemporaryStoreFlow(provider),
            new CreateFileSearchStoreInput("Temporary", ""),
            DeleteFileSearchStoreOutput.class);
    assertEquals("fileSearchStores/temp", result.name);
    assertEquals(4, calls.get());
  }

  @Test
  void generatesAfter503AndExcludesThoughtText() throws Exception {
    java.util.concurrent.atomic.AtomicInteger calls =
        new java.util.concurrent.atomic.AtomicInteger();
    GeminiClient provider =
        GeminiClient.fromProject(
            exampleProject("https://generativelanguage.googleapis.com/v1beta"),
            "gemini-api",
            request -> {
              int attempt = calls.incrementAndGet();
              assertEquals("POST", request.getMethod());
              assertEquals(
                  "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent",
                  request.getUrl());
              assertEquals(
                  "A new manual was published.",
                  GeminiClient.JSON
                      .readTree(request.getBody())
                      .at("/contents/0/parts/0/text")
                      .textValue());
              String body =
                  "{\"candidates\":[{\"finishReason\":\"STOP\",\"content\":{\"parts\":[{\"thought\":true,\"text\":\"internal\"},{\"text\":\"Manual"
                      + " published.\"}]}}]}";
              return io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse.buffered(
                  attempt == 1 ? 503 : 200,
                  null,
                  body.getBytes(java.nio.charset.StandardCharsets.UTF_8));
            });
    String text =
        read(new GenerateSummaryFlow(provider), "A new manual was published.", String.class);
    assertEquals("Manual published.", text);
    assertEquals(2, calls.get());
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
        new Thread(serving, "gemini-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        String flowId = "gemini-" + UUID.randomUUID();
        client.startFlow(flow, flowId, input);
        FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        value = result.getSingleOutput(output);
      }
      serving.get(30, TimeUnit.SECONDS);
      return value;
    }
  }

  static LoadedProject exampleProject(String baseUrl) throws IOException {
    InMemoryObjectStore objects = new InMemoryObjectStore();
    Scope scope = new Scope("gemini-directory", "preview");
    ObjectMapper json = new ObjectMapper();
    ConnectionStore connections = new ConnectionStore(objects, scope);
    connections.replaceCredential(
        new ConnectionKey("gemini", "gemini-api"), 0, material("test-secret-access-key"));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ConnectionConfiguration entry =
        new ConnectionConfiguration(
            "gemini",
            "gemini-api",
            "github.com/superdurable/dex-connectors-library/connectors/google/gemini/go",
            "google",
            json.createObjectNode().put("endpoint", baseUrl).put("maxResponseBytes", 0));
    Configuration written =
        configs
            .writeConfiguration(0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
            .getConfiguration();
    return ProjectConfigurationLoader.loadProjectFromObjectStore(
        objects, scope, configs.freezeConfiguration(written.getRevision()), null);
  }

  static CredentialMaterial material(String key) {
    return new CredentialMaterial(
        GeminiClient.JSON.createObjectNode().put("api_key", key), null, "apiKey");
  }
}
