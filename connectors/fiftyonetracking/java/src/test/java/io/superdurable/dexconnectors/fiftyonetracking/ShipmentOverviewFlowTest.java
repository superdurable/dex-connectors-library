// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fiftyonetracking;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.fiftyonetracking.ShipmentOverview.GetShipmentStatusCountsOperation;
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
class ShipmentOverviewFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        GetShipmentStatusCountsOperation operation =
                new GetShipmentStatusCountsOperation(
                        call -> new SecretString("secretTestKey"),
                        request -> {
                            int index = calls.getAndIncrement();
                            assertEquals("GET", request.getMethod());
                            assertEquals(
                                    "https://api.51tracking.com/v3/trackings/status",
                                    request.getUrl());
                            assertEquals(
                                    "secretTestKey",
                                    request.getHeaders().get("Tracking-Api-Key"));
                            assertEquals(
                                    "application/json", request.getHeaders().get("Content-Type"));
                            String body =
                                    "{\"code\":200,\"data\":{\"pending\":1,\"notfound\":2,\"transit\":3,\"pickup\":4,\"delivered\":9223372036854775807,\"expired\":6,\"undelivered\":7,\"exception\":8,\"private\":\"excluded\"}}";
                            return ProviderHttpResponse.buffered(
                                    index == 0 ? 503 : 200,
                                    ProviderHttpHeaders.EMPTY,
                                    body.getBytes(StandardCharsets.UTF_8));
                        },
                        1 << 20);
        ShipmentOverviewWorker.ShipmentOverviewFlow flow =
                new ShipmentOverviewWorker.ShipmentOverviewFlow(operation);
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
                new Thread(serving, "shipment-overview-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "java-shipment-overview-" + UUID.randomUUID();
                client.startFlow(
                        flow, flowId, new ShipmentOverviewWorker.ShipmentOverviewRequest());
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                ShipmentStatusCounts page = result.getSingleOutput(ShipmentStatusCounts.class);
                assertEquals(Long.MAX_VALUE, page.delivered);
                assertEquals(2, calls.get());
            }
            serving.get(30, TimeUnit.SECONDS);
        }
    }
}
