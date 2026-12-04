// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, PaymentLinkInspectionFlow } from './flow.js';
import {
  LookupCardBrandsByBINFlow,
  CapturePaymentFlow,
  CancelPaymentFlow,
  RefundPaymentFlow,
  ReversePaymentFlow,
  UpdateAuthorisedAmountFlow,
  ListPaymentMethodsFlow,
  CreatePaymentLinkFlow,
  ExpirePaymentLinkFlow,
} from './operations.js';

/** Serve the payment link inspection Flow with its static project connection. */
export async function runAdyenWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new PaymentLinkInspectionFlow(connection),
    new LookupCardBrandsByBINFlow(connection),
    new CapturePaymentFlow(connection),
    new CancelPaymentFlow(connection),
    new RefundPaymentFlow(connection),
    new ReversePaymentFlow(connection),
    new UpdateAuthorisedAmountFlow(connection),
    new ListPaymentMethodsFlow(connection),
    new CreatePaymentLinkFlow(connection),
    new ExpirePaymentLinkFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-adyen-ts-blobs'), maxBytes: 1 << 30 });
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
  runAdyenWorker(shutdown.signal).catch(error => {
    console.error('Adyen Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
