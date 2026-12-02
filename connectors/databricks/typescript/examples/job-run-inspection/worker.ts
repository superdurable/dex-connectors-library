// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, JobRunInspectionFlow } from './flow.js';
import { CreateJobFlow, UpdateJobNameFlow, DeleteJobFlow, ListJobsFlow, GetJobFlow, ListJobRunsFlow, RunJobFlow, CancelJobRunFlow } from './operations.js';

/** Serve the job_run inspection Flow with its static project connection. */
export async function runDatabricksWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new JobRunInspectionFlow(connection),
    new CreateJobFlow(connection),
    new UpdateJobNameFlow(connection),
    new DeleteJobFlow(connection),
    new ListJobsFlow(connection),
    new GetJobFlow(connection),
    new ListJobRunsFlow(connection),
    new RunJobFlow(connection),
    new CancelJobRunFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-databricks-ts-blobs'), maxBytes: 1 << 30 });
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
  runDatabricksWorker(shutdown.signal).catch(error => {
    console.error('Databricks Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
