// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mingdao;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.mingdao.WorksheetDirectory.ListWorksheetsOperation;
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
class WorksheetDirectoryFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        ListWorksheetsOperation operation =
                new ListWorksheetsOperation(
                        call ->
                                new WorksheetDirectory.Credentials(
                                        new SecretString("app-secret"),
                                        new SecretString("sign-secret")),
                        request -> {
                            int index = calls.getAndIncrement();
                            assertEquals(
                                    "https://api.mingdao.com/v3/app/worksheets/list",
                                    request.getUrl());
                            String body =
                                    "{\"success\":true,\"error_code\":1,\"data\":[{\"id\":\"sheet-123\",\"name\":\"客户表\",\"remark\":\"private"
                                        + " remark\",\"privateRow\":\"private customer\"}]}";
                            return ProviderHttpResponse.buffered(
                                    index == 0 ? 503 : 200,
                                    ProviderHttpHeaders.EMPTY,
                                    body.getBytes(StandardCharsets.UTF_8));
                        },
                        1 << 20);
        WorksheetDirectoryWorker.WorksheetDirectoryFlow flow =
                new WorksheetDirectoryWorker.WorksheetDirectoryFlow(operation);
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
                new Thread(serving, "worksheet-directory-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "java-worksheet-directory-" + UUID.randomUUID();
                client.startFlow(flow, flowId, new WorksheetDirectory.ListWorksheetsInput());
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                ListWorksheetsOutput page = result.getSingleOutput(ListWorksheetsOutput.class);
                assertEquals("sheet-123", page.worksheets.get(0).id);
                assertEquals("客户表", page.worksheets.get(0).name);
                assertEquals(2, calls.get());
            }
            serving.get(30, TimeUnit.SECONDS);
        }
    }
}
