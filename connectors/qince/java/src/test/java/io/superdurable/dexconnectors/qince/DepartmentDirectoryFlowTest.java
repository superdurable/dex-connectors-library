// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qince;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.qince.DepartmentDirectory.ListDepartmentsOperation;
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
class DepartmentDirectoryFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        java.util.Set<String> messageIds = java.util.concurrent.ConcurrentHashMap.newKeySet();
        ListDepartmentsOperation operation =
                new ListDepartmentsOperation(
                        call ->
                                new DepartmentDirectory.Credentials(
                                        "8519670967275282420",
                                        new SecretString("2EV5i30kYI6r7Hz817")),
                        "https://openapi.region2.qince.com",
                        request -> {
                            int index = calls.getAndIncrement();
                            String path = java.net.URI.create(request.getUrl()).getPath();
                            String[] parts = path.split("/");
                            assertEquals("8519670967275282420", parts[5]);
                            assertEquals("POST", request.getMethod());
                            assertEquals(32, parts[7].length());
                            org.junit.jupiter.api.Assertions.assertTrue(
                                    parts[8].matches("[a-f0-9]{32}"));
                            org.junit.jupiter.api.Assertions.assertTrue(messageIds.add(parts[8]));
                            String body =
                                    "{\"return_code\":0,\"msg_id\":\""
                                            + parts[8]
                                            + "\",\"response_data\":[{\"id\":\"D1\",\"org_code\":\"DD001\",\"org_name\":\"Domain\",\"org_status\":\"1\"}]}";
                            return ProviderHttpResponse.buffered(
                                    index == 0 ? 503 : 200,
                                    ProviderHttpHeaders.EMPTY,
                                    body.getBytes(StandardCharsets.UTF_8));
                        },
                        1 << 20);
        DepartmentDirectoryWorker.DepartmentDirectoryFlow flow =
                new DepartmentDirectoryWorker.DepartmentDirectoryFlow(operation);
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
                new Thread(serving, "department-directory-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "java-department-directory-" + UUID.randomUUID();
                client.startFlow(flow, flowId, "");
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                assertEquals(
                        "D1",
                        result.getSingleOutput(ListDepartmentsOutput.class).departments.get(0).id);
                org.junit.jupiter.api.Assertions.assertTrue(
                        result.getSingleOutput(ListDepartmentsOutput.class)
                                .departments
                                .get(0)
                                .active);
                assertEquals(2, calls.get());
            }
            serving.get(30, TimeUnit.SECONDS);
        }
    }
}
