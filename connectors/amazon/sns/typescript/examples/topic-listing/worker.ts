// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, TopicListingFlow } from './flow.js';
import { CreateTopicFlow, DeleteTopicFlow, SetTopicAttributeFlow, GetTopicAttributesFlow, PublishMessageFlow, SubscribeEndpointFlow, ListSubscriptionsByTopicFlow, ListSubscriptionsFlow, GetSubscriptionAttributesFlow, SetSubscriptionAttributeFlow, UnsubscribeEndpointFlow } from './operations.js';

/** Serve the Amazon SNS Flows with its static project connection. */
export async function runAmazonSNSWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([new TopicListingFlow(connection),
    new CreateTopicFlow(connection),
    new DeleteTopicFlow(connection),
    new SetTopicAttributeFlow(connection),
    new GetTopicAttributesFlow(connection),
    new PublishMessageFlow(connection),
    new SubscribeEndpointFlow(connection),
    new ListSubscriptionsByTopicFlow(connection),
    new ListSubscriptionsFlow(connection),
    new GetSubscriptionAttributesFlow(connection),
    new SetSubscriptionAttributeFlow(connection),
    new UnsubscribeEndpointFlow(connection)
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-sns-ts-blobs'), maxBytes: 1 << 30 });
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
  runAmazonSNSWorker(shutdown.signal).catch(error => {
    console.error('Amazon SNS Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
