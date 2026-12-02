// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, SubscriberInspectionFlow } from './flow.js';
import { GetSubscriberFlow, UpsertSubscriberFlow, ListTagsFlow, CreateTagFlow, TagSubscriberFlow, RemoveTagFromSubscriberFlow, ListCustomFieldsFlow, CreateCustomFieldFlow, UpdateCustomFieldFlow, DeleteCustomFieldFlow, ListFormsFlow, ListFormSubscribersFlow, AddSubscriberToFormFlow, ListSequencesFlow, ListSequenceSubscribersFlow, AddSubscriberToSequenceFlow, ListTagSubscribersFlow } from './operations.js';

/** Run the Kit example with its static project connection. */
export async function runKitWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([new SubscriberInspectionFlow(connection),
    new GetSubscriberFlow(connection),
    new UpsertSubscriberFlow(connection),
    new ListTagsFlow(connection),
    new CreateTagFlow(connection),
    new TagSubscriberFlow(connection),
    new RemoveTagFromSubscriberFlow(connection),
    new ListCustomFieldsFlow(connection),
    new CreateCustomFieldFlow(connection),
    new UpdateCustomFieldFlow(connection),
    new DeleteCustomFieldFlow(connection),
    new ListFormsFlow(connection),
    new ListFormSubscribersFlow(connection),
    new AddSubscriberToFormFlow(connection),
    new ListSequencesFlow(connection),
    new ListSequenceSubscribersFlow(connection),
    new AddSubscriberToSequenceFlow(connection),
    new ListTagSubscribersFlow(connection)
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-kit-ts-blobs'), maxBytes: 1 << 30 });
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
  runKitWorker(shutdown.signal).catch(error => { console.error('Kit Worker stopped', error instanceof Error ? error.name : 'unknown error'); process.exitCode = 1; });
}
