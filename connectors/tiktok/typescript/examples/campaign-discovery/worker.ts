// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, CampaignDiscoveryFlow } from './flow.js';
import { CreateAdFlow, UpdateAdFlow, CreateAdgroupFlow, UpdateAdgroupFlow, CreateCampaignFlow, UpdateCampaignFlow, UpdateCampaignStatusFlow, UpdateAdgroupStatusFlow, UpdateAdStatusFlow, ListAdgroupsFlow, ListAdsFlow } from './operations.js';

/** Serve the campaign discovery Flow with its static project connection. */
export async function runTikTokWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([new CampaignDiscoveryFlow(connection),
    new CreateAdFlow(connection),
    new UpdateAdFlow(connection),
    new CreateAdgroupFlow(connection),
    new UpdateAdgroupFlow(connection),
    new CreateCampaignFlow(connection),
    new UpdateCampaignFlow(connection),
    new UpdateCampaignStatusFlow(connection),
    new UpdateAdgroupStatusFlow(connection),
    new UpdateAdStatusFlow(connection),
    new ListAdgroupsFlow(connection),
    new ListAdsFlow(connection)
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-tiktok-ts-blobs'), maxBytes: 1 << 30 });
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
  runTikTokWorker(shutdown.signal).catch(error => {
    console.error('TikTok Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
