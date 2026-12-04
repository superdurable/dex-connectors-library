// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, AccountsFlow } from './flow.js';

import { CreateProjectFlow } from './create-project.js';
import { CreateTodoListFlow } from './create-todo-list.js';
import { CreateTodoFlow } from './create-todo.js';
import { CreateMessageFlow } from './create-message.js';
import { CreateScheduleEntryFlow } from './create-schedule-entry.js';
import { EnrollPersonFlow } from './enroll-person.js';
import { ResourceActionFlow } from './resource-actions.js';
import { UpdateTodoFlow } from './update-todo.js';
import { UpdateScheduleEntryFlow } from './update-schedule-entry.js';
import { ResourceFlow } from './resources.js';

/** Run the Accounts example with its static project connection. */
export async function runAccountsWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new AccountsFlow(connection),
    new ResourceFlow(connection),
    new ResourceActionFlow(connection),
    new CreateProjectFlow(connection),
    new CreateTodoListFlow(connection),
    new CreateTodoFlow(connection),
    new CreateMessageFlow(connection),
    new CreateScheduleEntryFlow(connection),
    new EnrollPersonFlow(connection),
    new UpdateTodoFlow(connection),
    new UpdateScheduleEntryFlow(connection),
  ]);
  const blobCache = openBlobCache({
    directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-basecamp-ts-blobs'),
    maxBytes: 1 << 30,
  });
  const worker = new Worker(registry, blobCache, {
    serverAddress: process.env.DEX_FLOW_SERVICE_ADDRESS || '127.0.0.1:8801',
  });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000, signal });
    if (!signal.aborted)
      await new Promise<void>((resolve) => signal.addEventListener('abort', () => resolve(), { once: true }));
  } finally {
    await worker.close();
    blobCache.close();
  }
}

if (process.argv[1]?.endsWith('/worker.ts')) {
  const shutdown = new AbortController();
  process.once('SIGINT', () => shutdown.abort());
  process.once('SIGTERM', () => shutdown.abort());
  runAccountsWorker(shutdown.signal).catch((error) => {
    console.error('Accounts Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
