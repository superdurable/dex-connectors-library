// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { InspectSubscriptionFlow } from '../billing-catalog/subscription.js';
import { InspectCustomerFlow } from '../billing-catalog/customer.js';
import { InspectInvoiceFlow } from '../billing-catalog/invoice.js';
import { InspectEventFlow } from '../billing-catalog/event.js';
import { ConnectionName, SubscriptionInspectionFlow } from './flow.js';

/** Serve the subscription inspection Flow with its static project connection. */
export async function runChargebeeWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new SubscriptionInspectionFlow(connection),
    new InspectSubscriptionFlow(connection),
    new InspectCustomerFlow(connection),
    new InspectInvoiceFlow(connection),
    new InspectEventFlow(connection),
  ]);
  const blobCache = openBlobCache({
    directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-chargebee-ts-blobs'),
    maxBytes: 1 << 30,
  });
  const worker = new Worker(registry, blobCache, {
    serverAddress: process.env.DEX_FLOW_SERVICE_ADDRESS || '127.0.0.1:8801',
  });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000, signal });
    if (!signal.aborted)
      await new Promise<void>((resolve) => signal.addEventListener('abort', () => resolve(), { once: true }));
  } finally {
    await worker.close();
    blobCache.close();
  }
}

if (process.argv[1]?.endsWith('/worker.ts')) {
  const shutdown = new AbortController();
  process.once('SIGINT', () => shutdown.abort());
  process.once('SIGTERM', () => shutdown.abort());
  runChargebeeWorker(shutdown.signal).catch((error) => {
    console.error('Chargebee Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
