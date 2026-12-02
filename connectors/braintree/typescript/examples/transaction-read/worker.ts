// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import * as operations from './operations.js';
import * as limitedFlows from './limited-flows.js';
import * as writeFlows from './write-flows.js';
import { ConnectionName, TransactionReadFlow } from './flow.js';

/** Serve the worker inspection Flow with its static project connection. */
export async function runBraintreeWorker(signal: AbortSignal): Promise<void> {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new TransactionReadFlow(connection),
    new operations.GetDisputeFlow(connection),
    new operations.SearchDisputesFlow(connection),
    new operations.SearchTransactionsFlow(connection),
    new operations.GetCustomerFlow(connection),
    new operations.GetPaymentMethodFlow(connection),
    new operations.GetRefundFlow(connection),
    new limitedFlows.AcceptDisputeFlow(connection),
    new limitedFlows.CreateDisputeTextEvidenceFlow(connection),
    new limitedFlows.CreateDisputeFileEvidenceFlow(connection),
    new limitedFlows.FinalizeDisputeFlow(connection),
    new limitedFlows.VaultPaymentMethodFlow(connection),
    new limitedFlows.UpdateCreditCardCardholderNameFlow(connection),
    new limitedFlows.UpdateCreditCardExpirationDateFlow(connection),
    new limitedFlows.UpdateCreditCardBillingAddressFlow(connection),
    new limitedFlows.CreateCustomerFlow(connection),
    new writeFlows.DeleteDisputeEvidenceFlow(connection),
    new writeFlows.ChargePaymentMethodFlow(connection),
    new writeFlows.CaptureTransactionFlow(connection),
    new writeFlows.VoidTransactionFlow(connection),
    new writeFlows.RefundTransactionFlow(connection),
    new writeFlows.DeletePaymentMethodFromVaultFlow(connection),
    new writeFlows.UpdateCustomerFlow(connection),
    new writeFlows.DeleteCustomerFlow(connection),
  ]);
  const blobCache = openBlobCache({ directory: process.env.DEX_BLOB_CACHE_DIR || join(tmpdir(), 'dex-braintree-ts-blobs'), maxBytes: 1 << 30 });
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
  runBraintreeWorker(shutdown.signal).catch(error => {
    console.error('Braintree Worker stopped', error instanceof Error ? error.name : 'unknown error');
    process.exitCode = 1;
  });
}
