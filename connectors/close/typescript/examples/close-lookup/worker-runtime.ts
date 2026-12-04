// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache, type BlobCache } from '@superdurable/dex';

import type { CloseLookupFlow } from './flow/workflow.js';

/** Serve the lead lookup and any related-record Flows until the host aborts. */
export async function runCloseLookupWorker(
  flow: CloseLookupFlow,
  signal: AbortSignal,
  relatedFlows: Registry['flows'] = [],
): Promise<void> {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new TypeError('DEX_FLOW_SERVICE_ADDRESS is required');
  const directory = await mkdtemp(join(tmpdir(), 'dex-close-worker-'));
  let cache: BlobCache | undefined;
  let worker: Worker | undefined;
  try {
    cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
    worker = new Worker(new Registry([flow, ...relatedFlows]), cache, { serverAddress: dexAddress });
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000, signal });
    await new Promise<void>((resolve) => {
      if (signal.aborted) {
        resolve();
        return;
      }
      signal.addEventListener('abort', () => resolve(), { once: true });
    });
  } finally {
    try {
      await worker?.close();
    } finally {
      cache?.close();
      await rm(directory, { recursive: true, force: true });
    }
  }
}
