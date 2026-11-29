// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.caoliao;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.caoliao.QRCodeDirectory.ListQRCodesOperation;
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
class QRCodeDirectoryFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        ListQRCodesOperation operation =
                new ListQRCodesOperation(
                        call -> new SecretString("caoliao-test-secret"),
                        "https://open.cli.im",
                        request -> {
                            int index = calls.getAndIncrement();
                            assertEquals(
                                    "https://open.cli.im/api/v2/rpc/qrcodes/list",
                                    request.getUrl());
                            String body =
                                    "{\"code\":0,\"data\":{\"list\":[{\"name\":\"巡逻点-1\",\"coding\":\"qk3mJHJ\",\"private\":\"omit\"}],\"next_page_token\":\"next-2\",\"total\":3334}}";
                            return ProviderHttpResponse.buffered(
                                    index == 0 ? 503 : 200,
                                    ProviderHttpHeaders.EMPTY,
                                    body.getBytes(StandardCharsets.UTF_8));
                        },
                        1 << 20);
        QRCodeDirectoryWorker.QRCodeDirectoryFlow flow =
                new QRCodeDirectoryWorker.QRCodeDirectoryFlow(operation);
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
                new Thread(serving, "qr-code-directory-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "java-qr-code-directory-" + UUID.randomUUID();
                client.startFlow(flow, flowId, new QRCodeDirectory.ListQRCodesInput(2, "next-1"));
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                ListQRCodesOutput page = result.getSingleOutput(ListQRCodesOutput.class);
                com.fasterxml.jackson.databind.ObjectMapper json =
                        new com.fasterxml.jackson.databind.ObjectMapper();
                assertEquals(
                        json.readTree(
                                "{\"nextPageToken\": \"next-2\", \"qrCodes\": [{\"coding\":"
                                        + " \"qk3mJHJ\", \"name\": \"巡逻点-1\"}], \"total\": 3334}"),
                        json.readTree(json.writeValueAsBytes(page)));
                assertEquals(2, calls.get());
            }
            serving.get(30, TimeUnit.SECONDS);
        }
    }
}
