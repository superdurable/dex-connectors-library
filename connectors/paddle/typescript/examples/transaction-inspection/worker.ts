// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import * as operations from './operations.js';
import * as limitedFlows from './limited-flows.js';
import * as safeFlows from './safe-flows.js';
import { ConnectionName, TransactionInspectionFlow } from './flow.js';

/** Serve the transaction inspection Flow with its static project connection. */
export async function runPaddleWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new TransactionInspectionFlow(connection),
    new operations.ListCustomersFlow(connection),
    new operations.GetCustomerFlow(connection),
    new operations.ListDiscountsFlow(connection),
    new operations.GetDiscountFlow(connection),
    new operations.ListProductsFlow(connection),
    new operations.GetProductFlow(connection),
    new operations.ListPricesFlow(connection),
    new operations.GetPriceFlow(connection),
    new operations.ListTransactionsFlow(connection),
    new operations.ListSubscriptionsFlow(connection),
    new operations.GetSubscriptionFlow(connection),
    new safeFlows.UpdateCustomerFlow(connection),
    new safeFlows.ArchiveCustomerFlow(connection),
    new safeFlows.UpdateDiscountFlow(connection),
    new safeFlows.ArchiveDiscountFlow(connection),
    new safeFlows.UpdateProductFlow(connection),
    new safeFlows.ArchiveProductFlow(connection),
    new safeFlows.UpdatePriceFlow(connection),
    new safeFlows.ArchivePriceFlow(connection),
    new safeFlows.UpdateTransactionFlow(connection),
    new safeFlows.CancelTransactionFlow(connection),
    new safeFlows.SetNextBillingDateFlow(connection),
    new limitedFlows.CreateCustomerFlow(connection),
    new limitedFlows.CreateDiscountFlow(connection),
    new limitedFlows.CreateProductFlow(connection),
    new limitedFlows.CreatePriceFlow(connection),
    new limitedFlows.CreateTransactionFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-paddle-ts-blobs'), maxBytes: 1 << 30 });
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
  runPaddleWorker(shutdown.signal).catch(error => {
    console.error('Paddle Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
