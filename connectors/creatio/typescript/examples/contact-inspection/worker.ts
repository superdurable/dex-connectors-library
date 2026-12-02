// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import * as operations from './operations.js';
import { ConnectionName, ContactInspectionFlow } from './flow.js';

/** Serve the Creatio Flows with its static project connection. */
export async function runCreatioWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new ContactInspectionFlow(connection),
    new operations.GetLeadFlow(connection),
    new operations.ListLeadsFlow(connection),
    new operations.CreateLeadFlow(connection),
    new operations.UpdateLeadFlow(connection),
    new operations.DeleteLeadFlow(connection),
    new operations.GetAccountFlow(connection),
    new operations.ListAccountsFlow(connection),
    new operations.CreateAccountFlow(connection),
    new operations.UpdateAccountFlow(connection),
    new operations.DeleteAccountFlow(connection),
    new operations.GetOpportunityFlow(connection),
    new operations.ListOpportunitiesFlow(connection),
    new operations.CreateOpportunityFlow(connection),
    new operations.UpdateOpportunityFlow(connection),
    new operations.DeleteOpportunityFlow(connection),
    new operations.GetActivityFlow(connection),
    new operations.ListActivitiesFlow(connection),
    new operations.CreateActivityFlow(connection),
    new operations.UpdateActivityFlow(connection),
    new operations.DeleteActivityFlow(connection),
    new operations.ListContactsFlow(connection),
    new operations.CreateContactFlow(connection),
    new operations.UpdateContactFlow(connection),
    new operations.DeleteContactFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-creatio-ts-blobs'), maxBytes: 1 << 30 });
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
  runCreatioWorker(shutdown.signal).catch(error => {
    console.error('Creatio Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
