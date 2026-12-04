// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.onebound;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.onebound.ProductDirectory.SearchProductsOperation;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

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
                                        new SecretString("testKey"),
                                        new SecretString("testSecret")),
                        "https://api-gw.onebound.cn",
                        request -> {
                            int index = calls.getAndIncrement();
                            assertEquals(
                                    "https://api-gw.onebound.cn/1688/item_search/?dateline=2026-01-01+08%3A00%3A00&key=testKey&page=2&page_size=40&q=gloves&sign=a19de45eb020c5cf5d62f823883e17ca",
                                    request.getUrl());
                            String body =
                                    "{\"error_code\":\"0000\",\"items\":{\"page\":\"2\",\"total_results\":43,\"item\":[{\"num_iid\":\"123456789\",\"title\":\"Work"
                                        + " gloves\",\"price\":\"12.00\",\"detail_url\":\"https://detail.1688.com/offer/123456789.html\"}]}}";
                            if (index == 2) body = body.replace("Work gloves", "testSecret");
                            return ProviderHttpResponse.buffered(
                                    index == 0 ? 503 : 200,
                                    ProviderHttpHeaders.EMPTY,
                                    body.getBytes(StandardCharsets.UTF_8));
                        },
                        1 << 20,
                        java.time.Clock.fixed(
                                java.time.Instant.ofEpochSecond(1767225600L),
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
                client.startFlow(
                        flow, flowId, new ProductDirectory.SearchProductsInput("gloves", 2));
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                ProductSearchPage page = result.getSingleOutput(ProductSearchPage.class);
                com.fasterxml.jackson.databind.ObjectMapper json =
                        new com.fasterxml.jackson.databind.ObjectMapper();
                assertEquals(
                        json.readTree(
                                "{\"pageNumber\": 2, \"products\": [{\"detailURL\":"
                                        + " \"https://detail.1688.com/offer/123456789.html\","
                                        + " \"price\": \"12.00\", \"productID\": \"123456789\","
                                        + " \"title\": \"Work gloves\"}], \"total\": 43}"),
                        json.readTree(json.writeValueAsBytes(page)));
                assertEquals(2, calls.get());
                String rejectedId = "java-onebound-echo-" + UUID.randomUUID();
                client.startFlow(
                        flow, rejectedId, new ProductDirectory.SearchProductsInput("gloves", 2));
                FlowResult rejected = client.waitForFlow(rejectedId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.FAILED, rejected.getStatus());
                org.junit.jupiter.api.Assertions.assertFalse(
                        rejected.getErrorMessage().contains("testSecret"));
                assertEquals(3, calls.get());
            }
            serving.get(30, TimeUnit.SECONDS);
        }
    }
}
