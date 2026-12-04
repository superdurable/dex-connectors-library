// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, PackageInspectionFlow } from './flow.js';
import { ListPackagesFlow, CreateDraftPackageFlow, UpdatePackageNameFlow, SendPackageFlow, TrashPackageFlow, DeletePackageFlow, ListSignerRolesFlow, GetSignerRoleFlow, AddSignerFlow, UpdateSignerFlow, RemoveSignerFlow } from './operations.js';

/** Serve the transaction inspection Flow with its static project connection. */
export async function runOneSpanSignWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([new PackageInspectionFlow(connection),
    new ListPackagesFlow(connection),
    new CreateDraftPackageFlow(connection),
    new UpdatePackageNameFlow(connection),
    new SendPackageFlow(connection),
    new TrashPackageFlow(connection),
    new DeletePackageFlow(connection),
    new ListSignerRolesFlow(connection),
    new GetSignerRoleFlow(connection),
    new AddSignerFlow(connection),
    new UpdateSignerFlow(connection),
    new RemoveSignerFlow(connection)
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-onespan-sign-ts-blobs'), maxBytes: 1 << 30 });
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
  runOneSpanSignWorker(shutdown.signal).catch(error => {
    console.error('OneSpanSign Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
