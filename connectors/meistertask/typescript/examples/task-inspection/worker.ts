// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import * as operations from './operations.js';
import * as limitedFlows from './limited-flows.js';
import * as safeFlows from './safe-flows.js';
import { ConnectionName, TaskInspectionFlow } from './flow.js';

/** Serve the worker inspection Flow with its static project connection. */
export async function runMeisterTaskTask(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new TaskInspectionFlow(connection),
    new operations.ListChecklistItemsFlow(connection),
    new operations.GetChecklistItemFlow(connection),
    new operations.ListTaskChecklistsFlow(connection),
    new operations.GetChecklistFlow(connection),
    new operations.ListProjectLabelsFlow(connection),
    new operations.ListTaskLabelsFlow(connection),
    new operations.ListCommentsFlow(connection),
    new operations.GetCommentFlow(connection),
    new operations.ListSectionsFlow(connection),
    new operations.GetSectionFlow(connection),
    new operations.ListProjectsFlow(connection),
    new operations.GetProjectFlow(connection),
    new operations.ListTasksFlow(connection),
    new safeFlows.UpdateChecklistItemFlow(connection),
    new safeFlows.DeleteChecklistItemFlow(connection),
    new safeFlows.UpdateChecklistFlow(connection),
    new safeFlows.DeleteChecklistFlow(connection),
    new safeFlows.RemoveTaskLabelFlow(connection),
    new safeFlows.DeleteCommentFlow(connection),
    new safeFlows.UpdateSectionFlow(connection),
    new safeFlows.UpdateProjectFlow(connection),
    new safeFlows.UpdateTaskFlow(connection),
    new limitedFlows.CreateChecklistItemFlow(connection),
    new limitedFlows.CreateTaskChecklistFlow(connection),
    new limitedFlows.AddTaskLabelFlow(connection),
    new limitedFlows.CreateCommentFlow(connection),
    new limitedFlows.CreateSectionFlow(connection),
    new limitedFlows.CreateProjectFlow(connection),
    new limitedFlows.CreateTaskFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-meistertask-ts-blobs'), maxBytes: 1 << 30 });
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
  runMeisterTaskTask(shutdown.signal).catch(error => {
    console.error('MeisterTask Task stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
