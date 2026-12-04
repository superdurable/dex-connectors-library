// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-alphavantage';
import { AlphaVantageQuoteDemo, ConnectionName } from './flow.js';

import { AlphaVantageSearchSymbolsTypeScript } from './search-symbols.js';
import { AlphaVantageGetTimeSeriesDailyTypeScript } from './get-time-series-daily.js';
import { AlphaVantageGetCurrencyExchangeRateTypeScript } from './get-currency-exchange-rate.js';
import { AlphaVantageGetMarketStatusTypeScript } from './get-market-status.js';
import { AlphaVantageGetTopGainersLosersTypeScript } from './get-top-gainers-losers.js';

const shutdown = new AbortController();
process.once('SIGINT', () => shutdown.abort());
process.once('SIGTERM', () => shutdown.abort());

try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const flows = [
    new AlphaVantageQuoteDemo(connection),
    new AlphaVantageSearchSymbolsTypeScript(connection),
    new AlphaVantageGetTimeSeriesDailyTypeScript(connection),
    new AlphaVantageGetCurrencyExchangeRateTypeScript(connection),
    new AlphaVantageGetMarketStatusTypeScript(connection),
    new AlphaVantageGetTopGainersLosersTypeScript(connection),
  ];
  const blobCache = openBlobCache({
    directory:
      process.env.DEX_BLOB_CACHE_DIR ||
      join(tmpdir(), 'dex-alphavantage-demo-blobs'),
    maxBytes: 1 << 30,
  });
  const worker = new Worker(new Registry(flows), blobCache, {
    serverAddress: process.env.DEX_FLOW_SERVICE_ADDRESS || '127.0.0.1:8801',
  });
  try {
    await worker.start();
    await worker.waitPullRegistered({
      timeoutMs: 10_000,
      signal: shutdown.signal,
    });
    if (!shutdown.signal.aborted)
      await new Promise<void>((resolve) =>
        shutdown.signal.addEventListener('abort', () => resolve(), {
          once: true,
        }),
      );
  } finally {
    await worker.close();
    blobCache.close();
  }
} catch (error) {
  console.error(
    'Alpha Vantage Worker stopped',
    error instanceof Error ? error.name : 'unknown error',
  );
  process.exitCode = 1;
}
