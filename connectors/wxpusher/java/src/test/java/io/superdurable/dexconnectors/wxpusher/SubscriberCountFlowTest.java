// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wxpusher;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.wxpusher.SubscriberCount.GetSubscriberCountOperation;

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
class SubscriberCountFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        GetSubscriberCountOperation operation =
                new GetSubscriberCountOperation(
                        call -> new SecretString("AT_demo*~+&/?"),
                        request -> {
                            int index = calls.getAndIncrement();
                            assertEquals(
                                    "https://wxpusher.zjiecode.com/api/fun/wxuser/v2?appToken=AT_demo%2A~%2B%26%2F%3F&page=1&pageSize=1",
                                    request.getUrl());
                            String body =
                                    "{\"code\":1000,\"success\":true,\"data\":{\"total\":9223372036854775807,\"page\":1,\"pageSize\":1,\"records\":[{\"uid\":\"discard-me\"}]}}";
                            return ProviderHttpResponse.buffered(
                                    index == 0 ? 503 : 200,
                                    ProviderHttpHeaders.EMPTY,
                                    body.getBytes(StandardCharsets.UTF_8));
                        },
                        1 << 20);
        SubscriberCountWorker.SubscriberCountFlow flow =
                new SubscriberCountWorker.SubscriberCountFlow(operation);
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
                new Thread(serving, "subscription-count-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "java-subscription-count-" + UUID.randomUUID();
                client.startFlow(flow, flowId, new SubscriberCountWorker.SubscriberCountRequest());
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                SubscriberCountResult page = result.getSingleOutput(SubscriberCountResult.class);
                assertEquals(Long.MAX_VALUE, page.total);
                assertEquals(2, calls.get());
            }
            serving.get(30, TimeUnit.SECONDS);
        }
    }
}
