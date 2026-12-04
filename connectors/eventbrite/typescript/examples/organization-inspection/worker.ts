// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, OrganizationInspectionFlow } from './flow.js';
import * as flows from './operations.js';

/** Run the Eventbrite example with its static project connection. */
export async function runEventbriteWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new OrganizationInspectionFlow(connection),
    new flows.GetEventFlow(connection),
    new flows.PublishEventFlow(connection),
    new flows.CreateEventFlow(connection),
    new flows.CopyEventFlow(connection),
    new flows.UpdateEventFlow(connection),
    new flows.UnpublishEventFlow(connection),
    new flows.CancelEventFlow(connection),
    new flows.DeleteEventFlow(connection),
    new flows.ListAttendeesByEventFlow(connection),
    new flows.ListAttendeesByOrganizationFlow(connection),
    new flows.GetOrderFlow(connection),
    new flows.ListOrdersByEventFlow(connection),
    new flows.ListOrdersByOrganizationFlow(connection),
    new flows.GetTicketClassFlow(connection),
    new flows.ListTicketClassesFlow(connection),
    new flows.UpdateTicketClassFlow(connection),
    new flows.CreateTicketClassFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-eventbrite-ts-blobs'), maxBytes: 1 << 30 });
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
  runEventbriteWorker(shutdown.signal).catch(error => { console.error('Eventbrite Worker stopped', error instanceof Error ? error.name : 'unknown error'); process.exitCode = 1; });
}
