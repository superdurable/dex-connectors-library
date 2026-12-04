// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, TransferInspectionFlow } from './flow.js';
import { ListProfilesFlow, GetProfileFlow, GetBalanceFlow, CreateBalanceFlow, ListBalancesFlow, ListAvailableBalanceCurrenciesFlow, ListPayinCurrenciesFlow, ListRecipientsFlow, GetExchangeRatesFlow, CreateQuoteFlow, GetQuoteFlow, CreateTransferFlow, CancelTransferFlow } from './operations.js';

/** Serve the transfer inspection Flow with its static project connection. */
export async function runWiseWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([new TransferInspectionFlow(connection),
    new ListProfilesFlow(connection),
    new GetProfileFlow(connection),
    new GetBalanceFlow(connection),
    new CreateBalanceFlow(connection),
    new ListBalancesFlow(connection),
    new ListAvailableBalanceCurrenciesFlow(connection),
    new ListPayinCurrenciesFlow(connection),
    new ListRecipientsFlow(connection),
    new GetExchangeRatesFlow(connection),
    new CreateQuoteFlow(connection),
    new GetQuoteFlow(connection),
    new CreateTransferFlow(connection),
    new CancelTransferFlow(connection)
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-wise-ts-blobs'), maxBytes: 1 << 30 });
  const worker = new Worker(registry, blobCache, { serverAddress: process.env.DEX_FLOW_SERVICE_ADDRESS || '127.0.0.1:8801' });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000, signal });
    if (!signal.aborted) await new Promise<void>(resolve => signal.addEventListener('abort', () => resolve(), { once: true }));
  } finally { await worker.close(); blobCache.close(); }
}

if (process.argv[1]?.endsWith('/worker.ts')) {
  const shutdown = new AbortController();
  process.once('SIGINT', () => shutdown.abort());
  process.once('SIGTERM', () => shutdown.abort());
  runWiseWorker(shutdown.signal).catch(error => {
    console.error('Wise Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
