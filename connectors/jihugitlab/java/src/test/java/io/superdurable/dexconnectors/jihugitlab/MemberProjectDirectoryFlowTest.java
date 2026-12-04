// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jihugitlab;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.jihugitlab.MemberProjectDirectory.ListMemberProjectsOperation;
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
class MemberProjectDirectoryFlowTest {
    @Test
    void retryThenComplete(@TempDir Path directory) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AtomicInteger calls = new AtomicInteger();
        ListMemberProjectsOperation operation =
                new ListMemberProjectsOperation(
                        call -> new SecretString("private-test-key"),
                        "https://jihulab.com",
                        request -> {
                            int index = calls.getAndIncrement();
                            assertEquals(
                                    "https://jihulab.com/api/v4/projects?membership=true&page=2&per_page=10",
                                    request.getUrl());
                            String body =
                                    "[{\"id\":9223372036854775807,\"name\":\"Example"
                                        + " Project\",\"path_with_namespace\":\"example-group/example-project\"}]";
                            return ProviderHttpResponse.buffered(
                                    index == 0 ? 503 : 200,
                                    new ProviderHttpHeaders(
                                            Collections.singletonMap(
                                                    "X-Next-Page",
                                                    Collections.singletonList("+003"))),
                                    body.getBytes(StandardCharsets.UTF_8));
                        },
                        1 << 20);
        MemberProjectDirectoryWorker.MemberProjectDirectoryFlow flow =
                new MemberProjectDirectoryWorker.MemberProjectDirectoryFlow(operation);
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
                new Thread(serving, "member-project-directory-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "java-member-project-directory-" + UUID.randomUUID();
                client.startFlow(
                        flow, flowId, new MemberProjectDirectory.ListMemberProjectsInput(2, 10));
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                ListMemberProjectsOutput page =
                        result.getSingleOutput(ListMemberProjectsOutput.class);
                assertEquals(3, page.nextPage);
                assertEquals(1, page.projects.size());
                assertEquals(Long.MAX_VALUE, page.projects.get(0).id);
                assertEquals("Example Project", page.projects.get(0).name);
                assertEquals("example-group/example-project", page.projects.get(0).path);
                assertEquals(2, calls.get());
            }
            serving.get(30, TimeUnit.SECONDS);
        }
    }
}
