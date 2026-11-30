// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webfeed;

import static org.junit.jupiter.api.Assertions.*;

import io.superdurable.dex.*;

import okhttp3.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.nio.file.Path;
import java.time.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;

@Tag("dex-dev")
class ReadFeedFlowTest {
    @TempDir Path directory;

    @Test
    void retriesAndReturnsFeed() throws Exception {
        AtomicInteger attempts = new AtomicInteger();
        WebFeedClient provider =
                new WebFeedClient(
                        new WebFeedClient.Config(),
                        Clock.systemUTC(),
                        request -> {
                            assertEquals("https://example.com/feed", request.url().toString());
                            return new Response.Builder()
                                    .protocol(Protocol.HTTP_1_1)
                                    .request(request)
                                    .code(attempts.incrementAndGet() == 1 ? 503 : 200)
                                    .message("feed")
                                    .header("Content-Type", "application/rss+xml")
                                    .body(
                                            ResponseBody.create(
                                                    null,
                                                    "<rss><channel><title>Engineering</title><item><guid>post-42</guid></item></channel></rss>"))
                                    .build();
                        });
        ReadFeedFlow.FeedRequest selection = new ReadFeedFlow.FeedRequest();
        selection.url = "https://example.com/feed";
        selection.limit = 2;
        Feed feed = read(new ReadFeedFlow(provider.readFeed()), selection, Feed.class);
        assertEquals(2, attempts.get());
        assertEquals("Engineering", feed.title);
        assertEquals("post-42", feed.items.get(0).id);
    }

    private <I, O> O read(Flow<I> flow, I input, Class<O> output) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        directory.resolve("blobs").toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address))) {
            FutureTask<Void> serving;
            O value;
            try (Worker worker =
                    new Worker(
                            registry,
                            cache,
                            WorkerOptions.newBuilder().serverAddress(address).build())) {
                serving =
                        new FutureTask<>(
                                () -> {
                                    worker.start();
                                    return null;
                                });
                new Thread(serving, "web-feed-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "web-feed-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                value = result.getSingleOutput(output);
            }
            serving.get(30, TimeUnit.SECONDS);
            return value;
        }
    }
}
