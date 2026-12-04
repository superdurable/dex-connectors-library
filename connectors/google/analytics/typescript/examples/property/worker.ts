// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { RealtimeReportFlow } from './run_realtime_report.js';
import { PropertiesFlow } from './list_properties.js';
import { DataStreamsFlow } from './list_data_streams.js';
import { ConnectionName, PropertyFlow } from './flow.js';

/** Run the Analytics 4 example with its static project connection. */
export async function runAnalytics4Worker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([new PropertiesFlow(connection), new RealtimeReportFlow(connection), new DataStreamsFlow(connection), new PropertyFlow(connection)]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-google-analytics-4-ts-blobs'), maxBytes: 1 << 30 });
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
  runAnalytics4Worker(shutdown.signal).catch(error => { console.error('Analytics 4 Worker stopped', error instanceof Error ? error.name : 'unknown error'); process.exitCode = 1; });
}
