// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.bmob;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.bmob.ClassCount.CountClassObjectsOperation;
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
class ClassCountFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        CountClassObjectsOperation operation =
                new CountClassObjectsOperation(
                        call ->
                                new ClassCount.Credentials(
                                        new SecretString("test-bmob-app"),
                                        new SecretString("test-bmob-rest-key")),
                        "https://bmob.example",
                        request -> {
                            int index = calls.getAndIncrement();
                            assertEquals("GET", request.getMethod());
                            assertEquals(
                                    "https://bmob.example/1/classes/GameScore?count=1&limit=0",
                                    request.getUrl());
                            assertEquals(
                                    "test-bmob-app",
                                    request.getHeaders().get("X-Bmob-Application-Id"));
                            assertEquals(
                                    "test-bmob-rest-key",
                                    request.getHeaders().get("X-Bmob-Rest-Api-Key"));
                            String body =
                                    "{\"count\":9223372036854775807,\"results\":[],\"ignored\":\"private\"}";
                            return ProviderHttpResponse.buffered(
                                    index == 0 ? 503 : 200,
                                    ProviderHttpHeaders.EMPTY,
                                    body.getBytes(StandardCharsets.UTF_8));
                        },
                        1 << 20);
        ClassCountWorker.ClassCountFlow flow = new ClassCountWorker.ClassCountFlow(operation);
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
                new Thread(serving, "class-count-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "java-class-count-" + UUID.randomUUID();
                ClassCountWorker.ClassCountRequest request =
                        new ClassCountWorker.ClassCountRequest();
                request.className = "GameScore";
                client.startFlow(flow, flowId, request);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                CountClassObjectsOutput page =
                        result.getSingleOutput(CountClassObjectsOutput.class);
                assertEquals(Long.MAX_VALUE, page.count);
                assertEquals(2, calls.get());
            }
            serving.get(30, TimeUnit.SECONDS);
        }
    }
}
