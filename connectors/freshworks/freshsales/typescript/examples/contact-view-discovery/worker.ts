// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import * as creates from './creates.js';
import * as reads from './reads.js';
import * as writes from './writes.js';
import { ConnectionName, ContactViewDiscoveryFlow } from './flow.js';

/** Run the Freshsales example with its static project connection. */
export async function runFreshsalesWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new ContactViewDiscoveryFlow(connection),
    new reads.ListContactsFlow(connection),
    new reads.ListAccountViewsFlow(connection),
    new reads.GetAccountFlow(connection),
    new reads.ListAccountsFlow(connection),
    new reads.ListDealViewsFlow(connection),
    new reads.GetDealFlow(connection),
    new reads.ListDealsFlow(connection),
    new reads.GetAppointmentFlow(connection),
    new reads.ListAppointmentsFlow(connection),
    new reads.GetSalesActivityFlow(connection),
    new reads.ListSalesActivitiesFlow(connection),
    new writes.UpdateContactFlow(connection),
    new writes.DeleteContactFlow(connection),
    new writes.UpdateAccountFlow(connection),
    new writes.DeleteAccountFlow(connection),
    new writes.UpdateDealFlow(connection),
    new writes.DeleteDealFlow(connection),
    new writes.UpdateNoteFlow(connection),
    new writes.DeleteNoteFlow(connection),
    new writes.UpdateAppointmentFlow(connection),
    new writes.DeleteAppointmentFlow(connection),
    new writes.UpdateSalesActivityFlow(connection),
    new writes.DeleteSalesActivityFlow(connection),
    new creates.CreateContactFlow(connection),
    new creates.CreateAccountFlow(connection),
    new creates.CreateDealFlow(connection),
    new creates.CreateNoteFlow(connection),
    new creates.CreateAppointmentFlow(connection),
    new creates.CreateSalesActivityFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-freshsales-ts-blobs'), maxBytes: 1 << 30 });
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
  runFreshsalesWorker(shutdown.signal).catch(error => { console.error('Freshsales Worker stopped', error instanceof Error ? error.name : 'unknown error'); process.exitCode = 1; });
}
