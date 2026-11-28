// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.ip138;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.ip138.TokenUsage.GetTokenUsageOperation;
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
class TokenUsageFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        GetTokenUsageOperation operation =
                new GetTokenUsageOperation(
                        call -> new SecretString("demo*~+&/?"),
                        request -> {
                            int index = calls.getAndIncrement();
                            assertEquals(
                                    "https://api.ip138.com/status/?token=demo%2A~%2B%26%2F%3F",
                                    request.getUrl());
                            String body =
                                    "{\"ret\":\"ok\",\"data\":{\"reqs\":3,\"hour\":20,\"package\":9223372036854775807},\"ignored\":\"discard-me\"}";
                            return ProviderHttpResponse.buffered(
                                    index == 0 ? 503 : 200,
                                    ProviderHttpHeaders.EMPTY,
                                    body.getBytes(StandardCharsets.UTF_8));
                        },
                        1 << 20);
        TokenUsageWorker.TokenUsageFlow flow = new TokenUsageWorker.TokenUsageFlow(operation);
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
                new Thread(serving, "token-usage-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "java-token-usage-" + UUID.randomUUID();
                client.startFlow(flow, flowId, new TokenUsageWorker.TokenUsageRequest());
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                GetTokenUsageOutput page = result.getSingleOutput(GetTokenUsageOutput.class);
                assertEquals(3, page.currentHourRequests);
                assertEquals(20, page.hourlyAllowance);
                assertEquals(Long.MAX_VALUE, page.packageQuota);
                assertEquals(2, calls.get());
            }
            serving.get(30, TimeUnit.SECONDS);
        }
    }
}
