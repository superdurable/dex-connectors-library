// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, ChannelReadFlow } from './flow.js';
import { CreateIdeaFlow, ListIdeasFlow, ListOrganizationsFlow, ListChannelsFlow, GetPostFlow, ListPostsFlow, CreatePostFlow, CreateScheduledPostFlow, PublishPostNowFlow, EditPostFlow, DeletePostFlow } from './operations.js';

/** Serve the Buffer Flows with its static project connection. */
export async function runBufferWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([new ChannelReadFlow(connection),
    new CreateIdeaFlow(connection),
    new ListIdeasFlow(connection),
    new ListOrganizationsFlow(connection),
    new ListChannelsFlow(connection),
    new GetPostFlow(connection),
    new ListPostsFlow(connection),
    new CreatePostFlow(connection),
    new CreateScheduledPostFlow(connection),
    new PublishPostNowFlow(connection),
    new EditPostFlow(connection),
    new DeletePostFlow(connection)
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-buffer-ts-blobs'), maxBytes: 1 << 30 });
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
  runBufferWorker(shutdown.signal).catch(error => {
    console.error('Buffer Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
