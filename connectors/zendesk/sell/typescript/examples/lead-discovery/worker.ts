// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, LeadDiscoveryFlow } from './flow.js';
import { ListRecordsFlow, GetRecordFlow, CreateRecordFlow, UpdateRecordFlow, DeleteRecordFlow, CreateLeadFlow, UpdateLeadFlow, DeleteLeadFlow } from './operations.js';

/** Run the Zendesk Sell example with its static project connection. */
export async function runZendeskSellWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new LeadDiscoveryFlow(connection),
    new ListRecordsFlow(connection),
    new GetRecordFlow(connection),
    new CreateRecordFlow(connection),
    new UpdateRecordFlow(connection),
    new DeleteRecordFlow(connection),
    new CreateLeadFlow(connection),
    new UpdateLeadFlow(connection),
    new DeleteLeadFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-zendesk-sell-ts-blobs'), maxBytes: 1 << 30 });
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
  runZendeskSellWorker(shutdown.signal).catch(error => { console.error('ZendeskSell Worker stopped', error instanceof Error ? error.name : 'unknown error'); process.exitCode = 1; });
}
