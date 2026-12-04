// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, CampaignFlow } from './flow.js';
import * as flows from './operations.js';

/** Run the worker example with its static project connection. */
export async function runCampaignWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new CampaignFlow(connection),
    new flows.ListAdsFlow(connection),
    new flows.GetAdFlow(connection),
    new flows.CreateResponsiveSearchAdFlow(connection),
    new flows.UpdateAdFlow(connection),
    new flows.DeleteAdFlow(connection),
    new flows.ListKeywordsFlow(connection),
    new flows.GetKeywordFlow(connection),
    new flows.CreateKeywordFlow(connection),
    new flows.UpdateKeywordFlow(connection),
    new flows.DeleteKeywordFlow(connection),
    new flows.ListAdGroupsFlow(connection),
    new flows.GetAdGroupFlow(connection),
    new flows.CreateAdGroupFlow(connection),
    new flows.UpdateAdGroupFlow(connection),
    new flows.DeleteAdGroupFlow(connection),
    new flows.GetCampaignFlow(connection),
    new flows.CreateCampaignFlow(connection),
    new flows.UpdateCampaignFlow(connection),
    new flows.DeleteCampaignFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-microsoft-advertising-ts-blobs'), maxBytes: 1 << 30 });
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
  runCampaignWorker(shutdown.signal).catch(error => { console.error('Microsoft Advertising Worker stopped', error instanceof Error ? error.name : 'unknown error'); process.exitCode = 1; });
}
