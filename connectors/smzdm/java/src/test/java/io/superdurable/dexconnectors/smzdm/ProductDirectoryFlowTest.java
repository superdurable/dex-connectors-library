// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.smzdm;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.smzdm.ProductDirectory.SearchProductsOperation;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.time.Duration;
import java.util.Collections;
import java.util.UUID;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

@Tag("dex-dev")
class ProductDirectoryFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        SearchProductsOperation operation =
                new SearchProductsOperation(
                        call ->
                                new ProductDirectory.Credentials(
                                        new SecretString("123456789"),
                                        new SecretString("88888888")),
                        "https://openapi.smzdm.com",
                        request -> {
                            int index = calls.getAndIncrement();
                            assertEquals(
                                    "https://openapi.smzdm.com/v1/searchapi/search/list?app_key=123456789&c=new_wiki&offset=0&request_from=dex&s=Laptop&sign=D504C1B72188E346CE127B775D8D624E&size=20&timestamp=1731510000",
                                    request.getUrl());
                            String body =
                                    "{\"status\":true,\"data\":{\"total_num\":1,\"offset\":0,\"page_size\":20,\"rows\":[{\"title\":\"Example"
                                        + " Laptop\",\"pro_price\":99.9}]}}";
                            if (index == 2) body = body.replace("Example Laptop", "88888888");
                            return ProviderHttpResponse.buffered(
                                    index == 0 ? 503 : 200,
                                    ProviderHttpHeaders.EMPTY,
                                    body.getBytes(StandardCharsets.UTF_8));
                        },
                        1 << 20,
                        "dex",
                        java.time.Clock.fixed(
                                java.time.Instant.ofEpochSecond(1731510000L),
                                java.time.ZoneOffset.UTC));
        ProductDirectoryWorker.ProductDirectoryFlow flow =
                new ProductDirectoryWorker.ProductDirectoryFlow(operation);
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(new BlobCacheConfig(directory.toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address))) {
            FutureTask<Void> serving;
            try (Worker worker =
                    new Worker(
                            registry,
                            cache,
                            WorkerOptions.newBuilder().serverAddress(address).build())) {
                serving =
                        new FutureTask<>(() -> {
                            worker.start();
                            return null;
                        });
                new Thread(serving, "product-directory-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "java-product-directory-" + UUID.randomUUID();
                client.startFlow(flow, flowId, new ProductDirectory.SearchProductsInput("Laptop"));
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                ProductPage page = result.getSingleOutput(ProductPage.class);
                com.fasterxml.jackson.databind.ObjectMapper json =
                        new com.fasterxml.jackson.databind.ObjectMapper();
                assertEquals(
                        json.readTree(
                                "{\"products\": [{\"priceYuan\": 99.9, \"title\": \"Example"
                                        + " Laptop\"}], \"total\": 1}"),
                        json.readTree(json.writeValueAsBytes(page)));
                assertEquals(2, calls.get());
                String rejectedId = "java-smzdm-echo-" + UUID.randomUUID();
                client.startFlow(
                        flow, rejectedId, new ProductDirectory.SearchProductsInput("Laptop"));
                FlowResult rejected = client.waitForFlow(rejectedId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.FAILED, rejected.getStatus());
                org.junit.jupiter.api.Assertions.assertFalse(
                        rejected.getErrorMessage().contains("88888888"));
                assertEquals(3, calls.get());
            }
            serving.get(30, TimeUnit.SECONDS);
        }
    }
}
