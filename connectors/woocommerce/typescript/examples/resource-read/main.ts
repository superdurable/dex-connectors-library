// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, ResourceReadFlow } from './flow/workflow.js';
import { GetOrderFlow, CreateOrderFlow, UpdateOrderFlow, ListCustomersFlow, GetCustomerFlow, CreateCustomerFlow, UpdateCustomerFlow, DeleteCustomerFlow, ListProductsFlow, GetProductFlow, CreateProductFlow, UpdateProductFlow, DeleteProductFlow, DeleteOrderFlow } from './operations.js';

const stop = new AbortController();
process.once('SIGINT', () => stop.abort());
process.once('SIGTERM', () => stop.abort());
const directory = await mkdtemp(join(tmpdir(), 'dex-woocommerce-worker-'));
try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(new Registry([new ResourceReadFlow(connection),
    new GetOrderFlow(connection),
    new CreateOrderFlow(connection),
    new UpdateOrderFlow(connection),
    new ListCustomersFlow(connection),
    new GetCustomerFlow(connection),
    new CreateCustomerFlow(connection),
    new UpdateCustomerFlow(connection),
    new DeleteCustomerFlow(connection),
    new ListProductsFlow(connection),
    new GetProductFlow(connection),
    new CreateProductFlow(connection),
    new UpdateProductFlow(connection),
    new DeleteProductFlow(connection),
    new DeleteOrderFlow(connection)
  ]), cache, { serverAddress: process.env.DEX_FLOW_SERVICE_ADDRESS || '127.0.0.1:8801' });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000, signal: stop.signal });
    if (!stop.signal.aborted) await new Promise<void>(resolve => stop.signal.addEventListener('abort', () => resolve(), { once: true }));
  } finally { await worker.close(); cache.close(); }
} catch (error) {
  console.error('WooCommerce Worker stopped', error instanceof Error ? error.name : 'unknown error');
  process.exitCode = 1;
} finally { await rm(directory, { recursive: true, force: true }); }
