// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, PaymentInspectionFlow } from './flow.js';
import { ListPaymentLinksFlow, GetPaymentLinkFlow, CreatePaymentLinkFlow, CancelPaymentLinkFlow, ListRefundsFlow, GetRefundFlow, CreateNormalRefundFlow, ListPaymentsFlow, CapturePaymentFlow, ListOrdersFlow, GetOrderFlow, CreateOrderFlow } from './operations.js';

/** Serve the payment inspection Flow with its static project connection. */
export async function runRazorpayWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([new PaymentInspectionFlow(connection),
    new ListPaymentLinksFlow(connection),
    new GetPaymentLinkFlow(connection),
    new CreatePaymentLinkFlow(connection),
    new CancelPaymentLinkFlow(connection),
    new ListRefundsFlow(connection),
    new GetRefundFlow(connection),
    new CreateNormalRefundFlow(connection),
    new ListPaymentsFlow(connection),
    new CapturePaymentFlow(connection),
    new ListOrdersFlow(connection),
    new GetOrderFlow(connection),
    new CreateOrderFlow(connection)
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-razorpay-ts-blobs'), maxBytes: 1 << 30 });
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
  runRazorpayWorker(shutdown.signal).catch(error => {
    console.error('Razorpay Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
