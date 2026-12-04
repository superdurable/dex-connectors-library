// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lianlianpay;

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
class PaymentFlowTest {

  @TempDir Path directory;

  @Test
  void retriesStoreUnavailableAndReturnsMatchingPaymentStatus() throws Exception {
    java.util.concurrent.atomic.AtomicInteger requests =
        new java.util.concurrent.atomic.AtomicInteger();
    LianLianPayClient lianlianpay =
        LianLianPayClient.fromProject(
            exampleProject(),
            "lianlianpay",
            request -> {
              int index = requests.incrementAndGet();
              String body =
                  "{\"ret_code\":\"0000\",\"txn_seqno\":\"ORDER123\",\"txn_status\":\"SUCCESS\"}";
              return io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpResponse.buffered(
                  index == 1 ? 503 : 200,
                  null,
                  body.getBytes(java.nio.charset.StandardCharsets.UTF_8));
            });
    QueryPaymentStatusFlow.QueryPaymentStatusRequest input =
        new QueryPaymentStatusFlow.QueryPaymentStatusRequest();
    input.merchantOrderId = "ORDER123";
    PaymentStatusResult output =
        read(
            new QueryPaymentStatusFlow(lianlianpay.queryPaymentStatus()),
            input,
            PaymentStatusResult.class);
    assertEquals(2, requests.get());
    assertEquals(
        LianLianPayClient.JSON.readTree(
            "{\"merchantOrderId\":\"ORDER123\",\"status\":\"SUCCESS\"}"),
        LianLianPayClient.JSON.readTree(LianLianPayClient.JSON.writeValueAsBytes(output)));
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
        new Thread(serving, "lianlianpay-worker").start();
        worker.waitPullRegistered(Duration.ofSeconds(30));
        String flowId = "lianlianpay-" + UUID.randomUUID();
        client.startFlow(flow, flowId, input);
        FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
        assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
        value = result.getSingleOutput(output);
      }
      serving.get(30, TimeUnit.SECONDS);
      return value;
    }
  }

  static LoadedProject exampleProject() throws IOException {
    InMemoryObjectStore objects = new InMemoryObjectStore();
    Scope scope = new Scope("lianlianpay-directory", "preview");
    ObjectMapper json = new ObjectMapper();
    ConnectionStore connections = new ConnectionStore(objects, scope);
    connections.replaceCredential(
        new ConnectionKey("lianlianpay", "lianlianpay"), 0, material(SyntheticMerchantKey.pem()));
    ConfigurationStore configs = new ConfigurationStore(objects, scope);
    ConnectionConfiguration entry =
        new ConnectionConfiguration(
            "lianlianpay",
            "lianlianpay",
            "github.com/superdurable/dex-connectors-library/connectors/lianlianpay/go",
            "lianlianpay",
            json.createObjectNode().put("timeout", 0).put("maxResponseBytes", 0));
    Configuration written =
        configs
            .writeConfiguration(0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
            .getConfiguration();
    return ProjectConfigurationLoader.loadProjectFromObjectStore(
        objects, scope, configs.freezeConfiguration(written.getRevision()), null);
  }

  static CredentialMaterial material(String key) {
    return new CredentialMaterial(
        LianLianPayClient.JSON
            .createObjectNode()
            .put("merchant_id", "2020042200284052")
            .put("private_key", key),
        null,
        "apiKey");
  }
}
