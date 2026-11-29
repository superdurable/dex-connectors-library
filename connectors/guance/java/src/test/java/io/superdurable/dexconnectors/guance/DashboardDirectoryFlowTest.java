// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.guance;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.guance.DashboardDirectory.ListDashboardsPageOperation;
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
class DashboardDirectoryFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        ListDashboardsPageOperation operation =
                new ListDashboardsPageOperation(
                        call -> new SecretString("test-key"),
                        request -> {
                            int index = calls.getAndIncrement();
                            assertEquals(
                                    "https://openapi.guance.com/api/v1/dashboards/list?pageIndex=9007199254740993&pageSize=20",
                                    request.getUrl());
                            String body =
                                    "{\"code\":200,\"success\":true,\"content\":[{\"uuid\":\"dashboard-1\",\"name\":\"Operations\",\"owner\":\"private\"}],\"pageInfo\":{\"count\":1,\"pageIndex\":9007199254740993,\"pageSize\":20,\"totalCount\":9223372036854775807}}";
                            return ProviderHttpResponse.buffered(
                                    index == 0 ? 503 : 200,
                                    ProviderHttpHeaders.EMPTY,
                                    body.getBytes(StandardCharsets.UTF_8));
                        },
                        1 << 20);
        DashboardDirectoryWorker.DashboardDirectoryFlow flow =
                new DashboardDirectoryWorker.DashboardDirectoryFlow(operation);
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
                new Thread(serving, "dashboard-directory-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "java-dashboard-directory-" + UUID.randomUUID();
                client.startFlow(
                        flow,
                        flowId,
                        new DashboardDirectory.ListDashboardsPageInput(9007199254740993L, 20));
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                ListDashboardsPageOutput page =
                        result.getSingleOutput(ListDashboardsPageOutput.class);
                assertEquals("dashboard-1", page.dashboards.get(0).uuid);
                assertEquals("Operations", page.dashboards.get(0).name);
                assertEquals(Long.MAX_VALUE, page.totalCount);
                assertEquals(9007199254740993L, page.pageIndex);
                assertEquals(20L, page.pageSize);
                assertEquals(2, calls.get());
            }
            serving.get(30, TimeUnit.SECONDS);
        }
    }
}
