// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pgyer;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.pgyer.UploadedAppDirectory.ListUploadedAppsOperation;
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
class UploadedAppDirectoryFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        ListUploadedAppsOperation operation =
                new ListUploadedAppsOperation(
                        call -> new SecretString("secretKey"),
                        "https://www.pgyer.com",
                        request -> {
                            int index = calls.getAndIncrement();
                            assertEquals(
                                    "https://www.pgyer.com/apiv2/app/listMy", request.getUrl());
                            String body =
                                    "{\"code\":0,\"message\":\"\",\"data\":[{\"appKey\":\"x1y2z3\",\"buildKey\":\"a1b2c3d4e5f6\",\"buildName\":\"Example"
                                        + " App\",\"buildType\":2,\"buildVersion\":\"1.1\",\"buildCreated\":\"2025-01-01"
                                        + " 10:00:00\",\"buildIdentifier\":\"com.example.app\"}]}";
                            return ProviderHttpResponse.buffered(
                                    index == 0 ? 503 : 200,
                                    ProviderHttpHeaders.EMPTY,
                                    body.getBytes(StandardCharsets.UTF_8));
                        },
                        1 << 20);
        UploadedAppDirectoryWorker.UploadedAppDirectoryFlow flow =
                new UploadedAppDirectoryWorker.UploadedAppDirectoryFlow(operation);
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
                new Thread(serving, "uploaded-app-directory-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "java-uploaded-app-directory-" + UUID.randomUUID();
                client.startFlow(flow, flowId, new UploadedAppDirectory.ListUploadedAppsInput(2));
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                UploadedAppPage page = result.getSingleOutput(UploadedAppPage.class);
                com.fasterxml.jackson.databind.ObjectMapper json =
                        new com.fasterxml.jackson.databind.ObjectMapper();
                assertEquals(
                        json.readTree(
                                "{\"apps\": [{\"appKey\": \"x1y2z3\", \"buildKey\":"
                                        + " \"a1b2c3d4e5f6\", \"buildType\": 2, \"createdAt\":"
                                        + " \"2025-01-01 10:00:00\", \"name\": \"Example App\","
                                        + " \"version\": \"1.1\"}]}"),
                        json.readTree(json.writeValueAsBytes(page)));
                assertEquals(2, calls.get());
            }
            serving.get(30, TimeUnit.SECONDS);
        }
    }
}
