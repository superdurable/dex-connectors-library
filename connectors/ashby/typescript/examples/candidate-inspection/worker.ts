// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import * as boundedWrites from './bounded-writes.js';
import * as reads from './reads.js';
import * as writes from './writes.js';
import { ConnectionName, CandidateInspectionFlow } from './flow.js';

/** Serve the candidate inspection Flow with its static project connection. */
export async function runAshbyWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new CandidateInspectionFlow(connection),
    new reads.ListApplicationFeedbackFlow(connection),
    new reads.ListInterviewsFlow(connection),
    new reads.GetInterviewFlow(connection),
    new reads.ListInterviewSchedulesFlow(connection),
    new reads.GetInterviewScheduleFlow(connection),
    new reads.ListApplicationsFlow(connection),
    new reads.GetApplicationFlow(connection),
    new reads.ListJobsFlow(connection),
    new reads.GetJobFlow(connection),
    new reads.SearchJobsFlow(connection),
    new reads.ListCandidateNotesFlow(connection),
    new reads.ListCandidateProjectsFlow(connection),
    new reads.SearchCandidatesFlow(connection),
    new reads.ListCandidatesFlow(connection),
    new writes.SubmitApplicationFeedbackFlow(connection),
    new writes.CancelInterviewScheduleFlow(connection),
    new writes.CancelInterviewEventFlow(connection),
    new writes.TransferApplicationFlow(connection),
    new writes.SetApplicationSourceFlow(connection),
    new writes.DeleteApplicationFlow(connection),
    new writes.UpdateJobTitleFlow(connection),
    new writes.SetJobStatusFlow(connection),
    new writes.AddCandidateProjectFlow(connection),
    new writes.RemoveCandidateProjectFlow(connection),
    new writes.AddCandidateTagFlow(connection),
    new writes.RemoveCandidateTagFlow(connection),
    new writes.UpdateCandidateFlow(connection),
    new boundedWrites.RequestApplicationFeedbackFlow(connection),
    new boundedWrites.CreateInterviewScheduleFlow(connection),
    new boundedWrites.CreateApplicationFlow(connection),
    new boundedWrites.ChangeApplicationStageFlow(connection),
    new boundedWrites.CreateJobFlow(connection),
    new boundedWrites.CreateCandidateNoteFlow(connection),
    new boundedWrites.CreateCandidateFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-ashby-ts-blobs'), maxBytes: 1 << 30 });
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
  runAshbyWorker(shutdown.signal).catch(error => {
    console.error('Ashby Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
