// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, BlobDownloadFlow } from './flow.js';
import { ListContainersFlow, GetContainerFlow, CreateContainerFlow, DeleteContainerFlow, ListBlobsFlow, PutBlobFlow, DeleteBlobFlow } from './operations.js';

/** Serve the blob download Flow with its static project connection. */
export async function runMicrosoftAzureBlobWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new BlobDownloadFlow(connection),
    new ListContainersFlow(connection),
    new GetContainerFlow(connection),
    new CreateContainerFlow(connection),
    new DeleteContainerFlow(connection),
    new ListBlobsFlow(connection),
    new PutBlobFlow(connection),
    new DeleteBlobFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-azureblob-ts-blobs'), maxBytes: 1 << 30 });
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
  runMicrosoftAzureBlobWorker(shutdown.signal).catch(error => {
    console.error('Azure Blob Storage Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
