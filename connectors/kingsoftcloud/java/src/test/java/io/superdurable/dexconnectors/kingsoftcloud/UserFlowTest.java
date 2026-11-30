// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftcloud;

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
class UserFlowTest {

  @TempDir Path directory;

  @Test
  void retriesIAMListingAndPersistsOnlyIdentityFields() throws Exception {
    java.util.concurrent.atomic.AtomicInteger requests =
        new java.util.concurrent.atomic.AtomicInteger();
    KingsoftCloudClient kingsoftcloud =
        KingsoftCloudClient.fromProject(
            exampleProject("https://iam.api.ksyun.com"),
            "kingsoftcloud",
            request -> {
              String body =
                  "{\"ListUserResult\": {\"Users\": {\"member\": [{\"UserId\": \"user-001\","
                      + " \"UserName\": \"example-user\", \"Email\":"
                      + " \"private@example.invalid\"}]}, \"IsTruncated\": true, \"Marker\":"
                      + " \"another-page=\"}}";
              return io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse.buffered(
                  requests.incrementAndGet() == 1 ? 503 : 200,
                  null,
                  body.getBytes(java.nio.charset.StandardCharsets.UTF_8));
            });
    ListUsersOutput output =
        read(
            new ListUsersFlow(kingsoftcloud.listUsers()),
            new ListUsersFlow.ListUsersRequest(),
            ListUsersOutput.class);
    assertEquals(2, requests.get());
    assertEquals(
        KingsoftCloudClient.JSON.readTree(
            "{\"hasMore\": true, \"nextMarker\": \"another-page=\", \"users\": [{\"userId\":"
                + " \"user-001\", \"userName\": \"example-user\"}]}"),
        KingsoftCloudClient.JSON.readTree(KingsoftCloudClient.JSON.writeValueAsBytes(output)));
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
        new Thread(serving, "kingsoftcloud-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        String flowId = "kingsoftcloud-" + UUID.randomUUID();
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
    Scope scope = new Scope("kingsoftcloud-directory", "preview");
    ObjectMapper json = new ObjectMapper();
    ConnectionStore connections = new ConnectionStore(objects, scope);
    connections.replaceCredential(
        new ConnectionKey("kingsoftcloud", "kingsoftcloud"), 0, material("test-secret-access-key"));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ConnectionConfiguration entry =
        new ConnectionConfiguration(
            "kingsoftcloud",
            "kingsoftcloud",
            "github.com/superdurable/dex-connectors-library/connectors/kingsoftcloud/go",
            "kingsoftcloud",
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
        KingsoftCloudClient.JSON
            .createObjectNode()
            .put("access_key_id", "test-access-key-id")
            .put("secret_access_key", key),
        null,
        "apiKey");
  }
}
