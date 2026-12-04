// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, ContactIDDiscoveryFlow } from './flow.js';
import {
  SearchContactIDsFlow,
  CreateContactFlow,
  UpdateContactFlow,
  DeleteContactFlow,
  ListContactNotesFlow,
  GetContactNoteFlow,
  CreateContactNoteFlow,
  UpdateContactNoteFlow,
  DeleteContactNoteFlow,
} from './operations.js';

/** Run the Nimble example with its static project connection. */
export async function runNimbleWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new ContactIDDiscoveryFlow(connection),
    new SearchContactIDsFlow(connection),
    new CreateContactFlow(connection),
    new UpdateContactFlow(connection),
    new DeleteContactFlow(connection),
    new ListContactNotesFlow(connection),
    new GetContactNoteFlow(connection),
    new CreateContactNoteFlow(connection),
    new UpdateContactNoteFlow(connection),
    new DeleteContactNoteFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-nimble-ts-blobs'), maxBytes: 1 << 30 });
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
  runNimbleWorker(shutdown.signal).catch(error => { console.error('Nimble Worker stopped', error instanceof Error ? error.name : 'unknown error'); process.exitCode = 1; });
}
