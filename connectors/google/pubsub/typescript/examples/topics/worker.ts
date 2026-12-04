// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, TopicsFlow } from './flow.js';
import { PublishMessageFlow, PullMessagesFlow, AcknowledgeMessagesFlow, ListSubscriptionsFlow, GetSubscriptionFlow, CreateSubscriptionFlow, UpdateSubscriptionLabelsFlow, DeleteSubscriptionFlow, GetTopicFlow, CreateTopicFlow, UpdateTopicLabelsFlow, DeleteTopicFlow } from './operations.js';

/** Run the Topics example with its static project connection. */
export async function runTopicsWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([new TopicsFlow(connection),
    new PublishMessageFlow(connection),
    new PullMessagesFlow(connection),
    new AcknowledgeMessagesFlow(connection),
    new ListSubscriptionsFlow(connection),
    new GetSubscriptionFlow(connection),
    new CreateSubscriptionFlow(connection),
    new UpdateSubscriptionLabelsFlow(connection),
    new DeleteSubscriptionFlow(connection),
    new GetTopicFlow(connection),
    new CreateTopicFlow(connection),
    new UpdateTopicLabelsFlow(connection),
    new DeleteTopicFlow(connection)
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-google-pubsub-ts-blobs'), maxBytes: 1 << 30 });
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
  runTopicsWorker(shutdown.signal).catch(error => { console.error('Topics Worker stopped', error instanceof Error ? error.name : 'unknown error'); process.exitCode = 1; });
}
