// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import * as operations from './operations.js';
import * as writeFlows from './write-flows.js';
import { ConnectionName, OpportunityInspectionFlow } from './flow.js';

/** Serve the opportunity inspection Flow with its static project connection. */
export async function runLeverWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new OpportunityInspectionFlow(connection),
    new operations.ListOpportunitiesFlow(connection),
    new operations.GetPostingFlow(connection),
    new operations.ListPostingsFlow(connection),
    new operations.GetNoteFlow(connection),
    new operations.ListNotesFlow(connection),
    new operations.GetInterviewFlow(connection),
    new operations.ListInterviewsFlow(connection),
    new operations.GetUserFlow(connection),
    new operations.ListUsersFlow(connection),
    new writeFlows.UpdateOpportunityStageFlow(connection),
    new writeFlows.SetOpportunityArchiveStateFlow(connection),
    new writeFlows.UpdatePostingFlow(connection),
    new writeFlows.UpdateNoteFlow(connection),
    new writeFlows.DeleteNoteFlow(connection),
    new writeFlows.UpdateInterviewFlow(connection),
    new writeFlows.DeleteInterviewFlow(connection),
    new writeFlows.UpdateUserFlow(connection),
    new writeFlows.DeactivateUserFlow(connection),
    new writeFlows.ReactivateUserFlow(connection),
    new writeFlows.CreateOpportunityFlow(connection),
    new writeFlows.CreatePostingFlow(connection),
    new writeFlows.CreateNoteFlow(connection),
    new writeFlows.CreateInterviewFlow(connection),
    new writeFlows.CreateUserFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-lever-ts-blobs'), maxBytes: 1 << 30 });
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
  runLeverWorker(shutdown.signal).catch(error => {
    console.error('Lever Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
