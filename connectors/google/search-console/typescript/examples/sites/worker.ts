// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, SitesFlow } from './flow.js';

import { GetSitemapFlow } from './getSitemap.js';
import { ListSitemapsFlow } from './listSitemaps.js';
import { GetSiteFlow } from './getSite.js';
import { QuerySearchAnalyticsFlow } from './querySearchAnalytics.js';
import { InspectURLFlow } from './inspectURL.js';

/** Run the Search Console example with its static project connection. */
export async function runSearchConsoleWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([new SitesFlow(connection),
    new GetSitemapFlow(connection),
    new ListSitemapsFlow(connection),
    new GetSiteFlow(connection),
    new QuerySearchAnalyticsFlow(connection),
    new InspectURLFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-google-search-console-ts-blobs'), maxBytes: 1 << 30 });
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
  runSearchConsoleWorker(shutdown.signal).catch(error => { console.error('Search Console Worker stopped', error instanceof Error ? error.name : 'unknown error'); process.exitCode = 1; });
}
