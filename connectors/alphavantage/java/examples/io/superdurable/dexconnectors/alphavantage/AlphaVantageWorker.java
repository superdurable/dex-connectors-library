// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;

/** Serve six read-only Alpha Vantage market data Flows. */
public final class AlphaVantageWorker {
    private AlphaVantageWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(AlphaVantageClient.fromProject(storage.load(), "alphavantage"));
        }
    }

    private static void serve(AlphaVantageClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        java.util.Arrays.<Flow<?>>asList(
                                new GetGlobalQuoteFlow(client.getGlobalQuote()),
                                new GetTimeSeriesDailyFlow(client.getTimeSeriesDaily()),
                                new SearchSymbolsFlow(client.searchSymbols()),
                                new GetCurrencyExchangeRateFlow(client.getCurrencyExchangeRate()),
                                new GetMarketStatusFlow(client.getMarketStatus()),
                                new GetTopGainersLosersFlow(client.getTopGainersLosers())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("alphavantage-blobs").toString(),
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
