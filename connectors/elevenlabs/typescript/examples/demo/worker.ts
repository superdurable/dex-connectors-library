// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-elevenlabs';
import { ConnectionName, ElevenLabsDemoFlow } from './flow.js';
import { ListModelsFlow, ListHistoryItemsFlow, GetHistoryItemFlow, DeleteHistoryItemFlow, GetVoiceFlow, EditVoiceMetadataFlow, DeleteVoiceFlow, UpdateVoiceSettingsFlow } from './operations.js';

/** Start the configured ElevenLabs Worker until interrupted. */
export async function runWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new ElevenLabsDemoFlow(connection),
    new ListModelsFlow(connection),
    new ListHistoryItemsFlow(connection),
    new GetHistoryItemFlow(connection),
    new DeleteHistoryItemFlow(connection),
    new GetVoiceFlow(connection),
    new EditVoiceMetadataFlow(connection),
    new DeleteVoiceFlow(connection),
    new UpdateVoiceSettingsFlow(connection),
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-elevenlabs-worker-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: process.env.DEX_FLOW_SERVICE_ADDRESS || '127.0.0.1:8801' });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000, signal });
    await new Promise<void>(resolve => {
      if (signal.aborted) { resolve(); return; }
      signal.addEventListener('abort', () => resolve(), { once: true });
    });
  } finally {
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}
