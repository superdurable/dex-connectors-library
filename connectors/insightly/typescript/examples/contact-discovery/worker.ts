// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, ContactDiscoveryFlow } from './flow.js';
import { ListRecordsFlow, GetRecordFlow, SearchRecordsFlow, CreateRecordFlow, UpdateRecordFlow, DeleteRecordFlow } from './operations.js';

/** Run the Insightly example with its static project connection. */
export async function runInsightlyWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new ContactDiscoveryFlow(connection),
    new ListRecordsFlow(connection),
    new GetRecordFlow(connection),
    new SearchRecordsFlow(connection),
    new CreateRecordFlow(connection),
    new UpdateRecordFlow(connection),
    new DeleteRecordFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-insightly-ts-blobs'), maxBytes: 1 << 30 });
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
  runInsightlyWorker(shutdown.signal).catch(error => { console.error('Insightly Worker stopped', error instanceof Error ? error.name : 'unknown error'); process.exitCode = 1; });
}
