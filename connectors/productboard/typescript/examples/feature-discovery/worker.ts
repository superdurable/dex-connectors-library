// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, FeatureDiscoveryFlow } from './flow.js';
import {
  GetFeatureFlow,
  CreateFeatureFlow,
  RenameFeatureFlow,
  DeleteFeatureFlow,
  ListNotesFlow,
  GetNoteFlow,
  CreateTextNoteFlow,
  RenameNoteFlow,
  ArchiveNoteFlow,
  DeleteNoteFlow,
} from './operations.js';

/** Serve the feature discovery Flow with its static project connection. */
export async function runProductboardWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new FeatureDiscoveryFlow(connection),
    new GetFeatureFlow(connection),
    new CreateFeatureFlow(connection),
    new RenameFeatureFlow(connection),
    new DeleteFeatureFlow(connection),
    new ListNotesFlow(connection),
    new GetNoteFlow(connection),
    new CreateTextNoteFlow(connection),
    new RenameNoteFlow(connection),
    new ArchiveNoteFlow(connection),
    new DeleteNoteFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-productboard-ts-blobs'), maxBytes: 1 << 30 });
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
  runProductboardWorker(shutdown.signal).catch(error => {
    console.error('Productboard Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
