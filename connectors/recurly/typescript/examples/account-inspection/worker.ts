// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, AccountInspectionFlow } from './flow.js';
import { ListInvoicesFlow, GetInvoiceFlow, ListPlansFlow, GetPlanFlow, CreatePlanFlow, RenamePlanFlow, DeletePlanFlow, ListSubscriptionsFlow, GetSubscriptionFlow, CancelSubscriptionFlow, ReactivateSubscriptionFlow, ListAccountsFlow, SetAccountTimeZoneFlow, ReactivateAccountFlow, CreateAccountFlow } from './operations.js';

/** Serve the account inspection Flow with its static project connection. */
export async function runRecurlyWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([new AccountInspectionFlow(connection),
    new ListInvoicesFlow(connection),
    new GetInvoiceFlow(connection),
    new ListPlansFlow(connection),
    new GetPlanFlow(connection),
    new CreatePlanFlow(connection),
    new RenamePlanFlow(connection),
    new DeletePlanFlow(connection),
    new ListSubscriptionsFlow(connection),
    new GetSubscriptionFlow(connection),
    new CancelSubscriptionFlow(connection),
    new ReactivateSubscriptionFlow(connection),
    new ListAccountsFlow(connection),
    new SetAccountTimeZoneFlow(connection),
    new ReactivateAccountFlow(connection),
    new CreateAccountFlow(connection)
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-recurly-ts-blobs'), maxBytes: 1 << 30 });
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
  runRecurlyWorker(shutdown.signal).catch(error => {
    console.error('Recurly Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
