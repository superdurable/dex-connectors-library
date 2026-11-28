// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.newsapi;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Arrays;
import java.util.Objects;

/** Serve all three NewsAPI queries on the named newsapi connection. */
public final class NewsAPIWorker {
    private NewsAPIWorker() {}

    /** Start a Worker with the private API key supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        SecretString key =
                new SecretString(
                        Objects.requireNonNull(
                                System.getenv("NEWSAPI_API_KEY"), "NEWSAPI_API_KEY is required"));
        NewsAPIClient client = new NewsAPIClient(call -> key);
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new SearchArticlesFlow(client.searchArticles()),
                                new GetTopHeadlinesFlow(client.getTopHeadlines()),
                                new ListSourcesFlow(client.listSources())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("newsapi-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }
}
