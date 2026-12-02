// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, CustomerReadFlow } from './flow.js';
import { ListCustomersFlow, CreateCustomerFlow, UpdateCustomerFlow, DeleteCustomerFlow, ListProductsFlow, GetProductFlow, CreateProductFlow, UpdateProductFlow, ArchiveProductFlow, ListInvoicesFlow, GetInvoiceFlow, CreateInvoiceFlow, UpdateInvoiceFlow, ApproveInvoiceFlow, DeleteInvoiceFlow, SendInvoiceFlow } from './operations.js';

/** Serve the Wave Flows with its static project connection. */
export async function runWaveWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([new CustomerReadFlow(connection),
    new ListCustomersFlow(connection),
    new CreateCustomerFlow(connection),
    new UpdateCustomerFlow(connection),
    new DeleteCustomerFlow(connection),
    new ListProductsFlow(connection),
    new GetProductFlow(connection),
    new CreateProductFlow(connection),
    new UpdateProductFlow(connection),
    new ArchiveProductFlow(connection),
    new ListInvoicesFlow(connection),
    new GetInvoiceFlow(connection),
    new CreateInvoiceFlow(connection),
    new UpdateInvoiceFlow(connection),
    new ApproveInvoiceFlow(connection),
    new DeleteInvoiceFlow(connection),
    new SendInvoiceFlow(connection)
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-wave-ts-blobs'), maxBytes: 1 << 30 });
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
  runWaveWorker(shutdown.signal).catch(error => {
    console.error('Wave Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
