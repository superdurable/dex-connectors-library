// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import * as boundedWrites from './bounded-writes.js';
import * as reads from './reads.js';
import * as writes from './writes.js';
import { ConnectionName, ContactReadFlow } from './flow.js';

/** Serve the worker inspection Flow with its static project connection. */
export async function runKeapWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new ContactReadFlow(connection),
    new reads.ListContactsFlow(connection),
    new reads.GetCompanyFlow(connection),
    new reads.ListCompaniesFlow(connection),
    new reads.GetContactNoteFlow(connection),
    new reads.ListContactNotesFlow(connection),
    new reads.ListContactTagsFlow(connection),
    new reads.GetOrderFlow(connection),
    new reads.ListOrdersFlow(connection),
    new reads.GetProductFlow(connection),
    new reads.ListProductsFlow(connection),
    new reads.ListEmailsFlow(connection),
    new reads.ListFilesFlow(connection),
    new writes.UpsertContactFlow(connection),
    new writes.DeleteContactFlow(connection),
    new writes.UpdateCompanyFlow(connection),
    new writes.DeleteCompanyFlow(connection),
    new writes.UpdateContactNoteFlow(connection),
    new writes.DeleteContactNoteFlow(connection),
    new writes.ApplyContactTagFlow(connection),
    new writes.RemoveContactTagFlow(connection),
    new writes.UpdateOrderTitleFlow(connection),
    new writes.DeleteOrderFlow(connection),
    new writes.UpdateProductFlow(connection),
    new writes.DeleteProductFlow(connection),
    new writes.DeleteEmailRecordFlow(connection),
    new writes.DeleteFileFlow(connection),
    new boundedWrites.CreateCompanyFlow(connection),
    new boundedWrites.CreateContactNoteFlow(connection),
    new boundedWrites.CreateOrderFlow(connection),
    new boundedWrites.CreateProductFlow(connection),
    new boundedWrites.CreateEmailRecordFlow(connection),
    new boundedWrites.SendEmailFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-keap-ts-blobs'), maxBytes: 1 << 30 });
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
  runKeapWorker(shutdown.signal).catch(error => {
    console.error('Keap Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
