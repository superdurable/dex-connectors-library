// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, SummarizeTextFlow } from './workflow.js';
import { DeleteResponseFlow, CreateConversationFlow, RetrieveConversationFlow, UpdateConversationFlow, DeleteConversationFlow, ListFilesFlow, DeleteFileFlow } from './operations.js';

const shutdown = new AbortController();
process.once('SIGINT', () => shutdown.abort());
process.once('SIGTERM', () => shutdown.abort());

try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const flow = new SummarizeTextFlow(connection);
  const cache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-openai-summary-ts'), maxBytes: 1 << 30 });
  try {
    const worker = new Worker(new Registry([
      flow,
      new DeleteResponseFlow(connection),
      new CreateConversationFlow(connection),
      new RetrieveConversationFlow(connection),
      new UpdateConversationFlow(connection),
      new DeleteConversationFlow(connection),
      new ListFilesFlow(connection),
      new DeleteFileFlow(connection),
    ]), cache, { serverAddress: process.env.DEX_FLOW_SERVICE_ADDRESS || '127.0.0.1:8801' });
    try {
      await worker.start();
      await worker.waitPullRegistered({ timeoutMs: 30_000, signal: shutdown.signal });
      if (!shutdown.signal.aborted) await new Promise<void>(resolve => shutdown.signal.addEventListener('abort', () => resolve(), { once: true }));
    } finally { await worker.close(); }
  } finally { cache.close(); }
} catch (error) {
  console.error('OpenAI summary Worker stopped', error instanceof Error ? error.name : 'unknown error');
  process.exitCode = 1;
}
