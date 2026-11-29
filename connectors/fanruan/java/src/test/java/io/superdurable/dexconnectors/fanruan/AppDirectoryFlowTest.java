// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fanruan;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.fanruan.AppDirectory.ListAppsPageOperation;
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
class AppDirectoryFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        ListAppsPageOperation operation =
                new ListAppsPageOperation(
                        call -> new SecretString("test-key"),
                        request -> {
                            int index = calls.getAndIncrement();
                            assertEquals(
                                    "https://api.jiandaoyun.com/api/v5/app/list", request.getUrl());
                            com.fasterxml.jackson.databind.JsonNode selection =
                                    new com.fasterxml.jackson.databind.ObjectMapper()
                                            .readTree(request.getBody());
                            assertEquals(9007199254740993L, selection.get("skip").longValue());
                            assertEquals(2, selection.get("limit").intValue());
                            String body =
                                    "{\"apps\":[{\"app_id\":\"app-1\",\"name\":\"采购系统\",\"private\":\"secret-record\"},{\"app_id\":\"app-2\",\"name\":\"库存系统\"}]}";
                            return ProviderHttpResponse.buffered(
                                    index == 0 ? 503 : 200,
                                    ProviderHttpHeaders.EMPTY,
                                    body.getBytes(StandardCharsets.UTF_8));
                        },
                        1 << 20);
        AppDirectoryWorker.AppDirectoryFlow flow =
                new AppDirectoryWorker.AppDirectoryFlow(operation);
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
                new Thread(serving, "app-directory-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "java-app-directory-" + UUID.randomUUID();
                client.startFlow(
                        flow, flowId, new AppDirectory.ListAppsPageInput(9007199254740993L, 2));
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                ListAppsPageOutput page = result.getSingleOutput(ListAppsPageOutput.class);
                assertEquals("app-1", page.apps.get(0).id);
                assertEquals("采购系统", page.apps.get(0).name);
                assertEquals(9007199254740995L, page.nextSkip);
                assertEquals(2, calls.get());
            }
            serving.get(30, TimeUnit.SECONDS);
        }
    }
}
