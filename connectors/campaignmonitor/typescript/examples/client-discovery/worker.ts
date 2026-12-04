// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, ClientDiscoveryFlow } from './flow.js';
import { ListCampaignsFlow, GetCampaignSummaryFlow, CreateDraftCampaignFlow, SendCampaignFlow, SendCampaignPreviewFlow, UnscheduleCampaignFlow, DeleteCampaignFlow, ListSegmentsFlow, GetSegmentFlow, CreateSegmentFlow, UpdateSegmentFlow, DeleteSegmentFlow, GetListFlow, CreateListFlow, UpdateListFlow, DeleteListFlow, ListSubscribersFlow, ListSubscriberListsFlow, GetSubscriberFlow, UpsertSubscriberFlow, UpdateSubscriberFlow, DeleteSubscriberFlow, UnsubscribeSubscriberFlow } from './operations.js';

/** Run the Campaign Monitor example with its static project connection. */
export async function runCampaignMonitorWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([new ClientDiscoveryFlow(connection),
    new ListCampaignsFlow(connection),
    new GetCampaignSummaryFlow(connection),
    new CreateDraftCampaignFlow(connection),
    new SendCampaignFlow(connection),
    new SendCampaignPreviewFlow(connection),
    new UnscheduleCampaignFlow(connection),
    new DeleteCampaignFlow(connection),
    new ListSegmentsFlow(connection),
    new GetSegmentFlow(connection),
    new CreateSegmentFlow(connection),
    new UpdateSegmentFlow(connection),
    new DeleteSegmentFlow(connection),
    new GetListFlow(connection),
    new CreateListFlow(connection),
    new UpdateListFlow(connection),
    new DeleteListFlow(connection),
    new ListSubscribersFlow(connection),
    new ListSubscriberListsFlow(connection),
    new GetSubscriberFlow(connection),
    new UpsertSubscriberFlow(connection),
    new UpdateSubscriberFlow(connection),
    new DeleteSubscriberFlow(connection),
    new UnsubscribeSubscriberFlow(connection)
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-campaignmonitor-ts-blobs'), maxBytes: 1 << 30 });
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
  runCampaignMonitorWorker(shutdown.signal).catch(error => { console.error('Campaign Monitor Worker stopped', error instanceof Error ? error.name : 'unknown error'); process.exitCode = 1; });
}
