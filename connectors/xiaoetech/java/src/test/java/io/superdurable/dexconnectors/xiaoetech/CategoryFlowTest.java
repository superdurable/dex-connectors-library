// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xiaoetech;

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
class CategoryFlowTest {

  @TempDir Path directory;

  @Test
  void refreshesExpiredTokenWhenDexRetriesTheQuery() throws Exception {
    java.util.concurrent.atomic.AtomicInteger requests =
        new java.util.concurrent.atomic.AtomicInteger();
    XiaoeTechClient xiaoetech =
        XiaoeTechClient.fromProject(
            exampleProject("https://api.xiaoe-tech.com"),
            "xiaoetech",
            request -> {
              int index = requests.incrementAndGet();
              boolean tokenCall = index == 1 || index == 3;
              assertEquals(tokenCall, request.getUrl().contains("/token?"));
              String body;
              if (tokenCall)
                body =
                    "{\"code\":0,\"data\":{\"access_token\":\"token-"
                        + index
                        + "\",\"expires_in\":7200}}";
              else {
                assertEquals(
                    index == 2 ? "token-1" : "token-3",
                    XiaoeTechClient.JSON
                        .readTree(request.getBody())
                        .required("access_token")
                        .asText());
                body =
                    index == 2
                        ? "{\"code\":2008}"
                        : "{\"code\":0,\"data\":[{\"id\":12,\"title\":\"Foods\",\"has_children\":1,\"parent_id\":0}]}";
              }
              return io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse.buffered(
                  200, null, body.getBytes(java.nio.charset.StandardCharsets.UTF_8));
            });
    ListRootGoodsCategoriesOutput output =
        read(
            new ListRootGoodsCategoriesFlow(xiaoetech.listRootGoodsCategories()),
            new ListRootGoodsCategoriesFlow.ListRootGoodsCategoriesRequest(),
            ListRootGoodsCategoriesOutput.class);
    assertEquals(4, requests.get());
    assertEquals(
        XiaoeTechClient.JSON.readTree(
            "{\"categories\":[{\"id\":12,\"title\":\"Foods\",\"hasChildren\":true}]}"),
        XiaoeTechClient.JSON.readTree(XiaoeTechClient.JSON.writeValueAsBytes(output)));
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
        new Thread(serving, "xiaoetech-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        String flowId = "xiaoetech-" + UUID.randomUUID();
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
    Scope scope = new Scope("xiaoetech-directory", "preview");
    ObjectMapper json = new ObjectMapper();
    ConnectionStore connections = new ConnectionStore(objects, scope);
    connections.replaceCredential(
        new ConnectionKey("xiaoetech", "xiaoetech"), 0, material("private-test-key"));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ConnectionConfiguration entry =
        new ConnectionConfiguration(
            "xiaoetech",
            "xiaoetech",
            "github.com/superdurable/dex-connectors-library/connectors/xiaoetech/go",
            "xiaoetech",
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

  static CredentialMaterial material(String key) {
    return new CredentialMaterial(
        XiaoeTechClient.JSON
            .createObjectNode()
            .put("app_id", "test-app")
            .put("client_id", "test-id")
            .put("secret_key", key),
        null,
        "apiKey");
  }
}
