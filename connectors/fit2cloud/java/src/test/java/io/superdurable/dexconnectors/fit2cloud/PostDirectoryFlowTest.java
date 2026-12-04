// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fit2cloud;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.fit2cloud.PostDirectory.ListPostsOperation;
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
class PostDirectoryFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        ListPostsOperation operation =
                new ListPostsOperation(
                        call -> new SecretString("pat_private-test-key"),
                        "https://halo.example.com",
                        request -> {
                            int index = calls.getAndIncrement();
                            assertEquals(
                                    "https://halo.example.com/apis/content.halo.run/v1alpha1/posts?page=2&size=10",
                                    request.getUrl());
                            String body =
                                    "{\"items\":[{\"metadata\":{\"name\":\"example-post\"},\"spec\":{\"title\":\"Example"
                                        + " Post\",\"slug\":\"example-post\",\"publish\":true,\"visible\":\"PUBLIC\",\"owner\":\"private\"}}],\"hasNext\":true,\"page\":2,\"size\":10,\"total\":11}";
                            return ProviderHttpResponse.buffered(
                                    index == 0 ? 503 : 200,
                                    ProviderHttpHeaders.EMPTY,
                                    body.getBytes(StandardCharsets.UTF_8));
                        },
                        1 << 20);
        PostDirectoryWorker.PostDirectoryFlow flow =
                new PostDirectoryWorker.PostDirectoryFlow(operation);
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
                new Thread(serving, "post-directory-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "java-post-directory-" + UUID.randomUUID();
                client.startFlow(flow, flowId, new PostDirectory.ListPostsInput(2, 10));
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                ListPostsOutput page = result.getSingleOutput(ListPostsOutput.class);
                com.fasterxml.jackson.databind.ObjectMapper json =
                        new com.fasterxml.jackson.databind.ObjectMapper();
                assertEquals(
                        json.readTree(
                                "{\"nextPage\": 3, \"posts\": [{\"name\": \"example-post\","
                                    + " \"published\": true, \"slug\": \"example-post\", \"title\":"
                                    + " \"Example Post\", \"visibility\": \"PUBLIC\"}]}"),
                        json.readTree(json.writeValueAsBytes(page)));
                assertEquals(2, calls.get());
            }
            serving.get(30, TimeUnit.SECONDS);
        }
    }
}
