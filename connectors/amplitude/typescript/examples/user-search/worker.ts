// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, UserSearchFlow } from './flow.js';
import { QueryChartFlow, GetActiveUserCountsFlow, GetUserActivityFlow, TrackEventFlow, IdentifyUserFlow, UnsetUserPropertyFlow } from './operations.js';

/** Serve the Amplitude example Flows with its static project connection. */
export async function runAmplitudeWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new UserSearchFlow(connection),
    new QueryChartFlow(connection),
    new GetActiveUserCountsFlow(connection),
    new GetUserActivityFlow(connection),
    new TrackEventFlow(connection),
    new IdentifyUserFlow(connection),
    new UnsetUserPropertyFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-amplitude-ts-blobs'), maxBytes: 1 << 30 });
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
  runAmplitudeWorker(shutdown.signal).catch(error => {
    console.error('Amplitude Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
