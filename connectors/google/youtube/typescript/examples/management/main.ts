// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-google-youtube';
import * as flows from './operations.js';

const stop = new AbortController();
const stopWorker = (): void => { stop.abort(); };
process.once('SIGINT', stopWorker);
process.once('SIGTERM', stopWorker);
const directory = await mkdtemp(join(tmpdir(), 'dex-youtube-management-'));
const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, flows.ConnectionName);
  const registry = new Registry([
    new flows.ListChannelsFlow(connection),
    new flows.UpdateChannelFlow(connection),
    new flows.ListVideosFlow(connection),
    new flows.ListVideoCategoriesFlow(connection),
    new flows.RateVideoFlow(connection),
    new flows.DeleteVideoFlow(connection),
    new flows.UpdateVideoFlow(connection),
    new flows.CreatePlaylistFlow(connection),
    new flows.GetPlaylistItemFlow(connection),
    new flows.DeletePlaylistItemFlow(connection),
    new flows.GetPlaylistFlow(connection),
    new flows.ListPlaylistsFlow(connection),
    new flows.UpdatePlaylistFlow(connection),
    new flows.DeletePlaylistFlow(connection),
  ]);
  const worker = new Worker(registry, cache, { serverAddress: process.env.DEX_FLOW_SERVICE_ADDRESS || '127.0.0.1:8801' });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000, signal: stop.signal });
    if (!stop.signal.aborted) await new Promise<void>(resolve => stop.signal.addEventListener('abort', () => resolve(), { once: true }));
  } finally { await worker.close(); }
} finally {
  process.off('SIGINT', stopWorker);
  process.off('SIGTERM', stopWorker);
  cache.close();
  await rm(directory, { recursive: true, force: true });
}
