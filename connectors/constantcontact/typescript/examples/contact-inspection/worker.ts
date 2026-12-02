// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, ContactInspectionFlow } from './flow.js';
import { GetSegmentFlow, ListSegmentsFlow, CreateSegmentFlow, UpdateSegmentFlow, DeleteSegmentFlow, GetActivityFlow, ListActivitiesFlow, CreateContactFlow, ListContactsFlow, UpdateContactFlow, DeleteContactFlow, GetContactListFlow, ListContactListsFlow, CreateContactListFlow, UpdateContactListFlow, DeleteContactListFlow } from './operations.js';

/** Serve the Constant Contact Flows with its static project connection. */
export async function runConstantContactWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([new ContactInspectionFlow(connection),
    new GetSegmentFlow(connection),
    new ListSegmentsFlow(connection),
    new CreateSegmentFlow(connection),
    new UpdateSegmentFlow(connection),
    new DeleteSegmentFlow(connection),
    new GetActivityFlow(connection),
    new ListActivitiesFlow(connection),
    new CreateContactFlow(connection),
    new ListContactsFlow(connection),
    new UpdateContactFlow(connection),
    new DeleteContactFlow(connection),
    new GetContactListFlow(connection),
    new ListContactListsFlow(connection),
    new CreateContactListFlow(connection),
    new UpdateContactListFlow(connection),
    new DeleteContactListFlow(connection)
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-constantcontact-ts-blobs'), maxBytes: 1 << 30 });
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
  runConstantContactWorker(shutdown.signal).catch(error => {
    console.error('Constant Contact Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
