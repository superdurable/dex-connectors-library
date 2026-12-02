// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Worker, openBlobCache, type Registry } from '@superdurable/dex';

/** Run the registered Zendesk Flows until shutdown. */
export async function runCustomerIssueWorker(registry: Registry, signal: AbortSignal, serverAddress: string, blobCacheDirectory: string): Promise<void> {
  const blobCache = openBlobCache({ directory: blobCacheDirectory, maxBytes: 1 << 30 });
  try {
    const worker = new Worker(registry, blobCache, { serverAddress });
    try {
      await worker.start();
      await worker.waitPullRegistered({ timeoutMs: 10_000, signal });
      if (!signal.aborted) await new Promise<void>(resolve => signal.addEventListener('abort', () => resolve(), { once: true }));
    } finally { await worker.close(); }
  } finally { blobCache.close(); }
}
