// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, PostCreationFlow } from './post-creation-flow.js';
import { PostLookupFlow } from './post-lookup-flow.js';
import { PostListFlow } from './post-list-flow.js';
import {
  UpdatePostFlow,
  DeletePostFlow,
  CreatePageFlow,
  GetPageFlow,
  ListPagesFlow,
  UpdatePageFlow,
  DeletePageFlow,
  GetUserFlow,
  ListUsersFlow,
  UpdateUserFlow,
} from './operations.js';

/** Run the WordPress examples with one Dex Web connection. */
export async function runWordPressWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new PostCreationFlow(connection), new PostLookupFlow(connection), new PostListFlow(connection),
    new UpdatePostFlow(connection),
    new DeletePostFlow(connection),
    new CreatePageFlow(connection),
    new GetPageFlow(connection),
    new ListPagesFlow(connection),
    new UpdatePageFlow(connection),
    new DeletePageFlow(connection),
    new GetUserFlow(connection),
    new ListUsersFlow(connection),
    new UpdateUserFlow(connection),
  ]);
  const cache = openBlobCache({
    directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-wordpress-ts-blobs'),
    maxBytes: 1 << 30,
  });
  const worker = new Worker(registry, cache, {
    serverAddress: process.env.DEX_FLOW_SERVICE_ADDRESS || '127.0.0.1:8801',
  });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000, signal });
    if (!signal.aborted) await new Promise<void>(resolve => signal.addEventListener('abort', () => resolve(), { once: true }));
  } finally { await worker.close(); cache.close(); }
}

if (process.argv[1]?.endsWith('/worker.ts')) {
  const shutdown = new AbortController();
  process.once('SIGINT', () => shutdown.abort());
  process.once('SIGTERM', () => shutdown.abort());
  runWordPressWorker(shutdown.signal).catch(error => {
    console.error('WordPress Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
