// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Registry } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-shopify';
import { ConnectionName, GetOrderFlow } from './flow/workflow.js';
import { runGetOrderWorker } from './worker-runtime.js';
import { ListOrdersFlow, CountOrdersFlow, CreateOrderFlow, UpdateOrderFlow, DeleteOrderFlow, GetProductFlow, ListProductsFlow, CreateProductFlow, UpdateProductFlow, DeleteProductFlow } from './operations.js';

const stop = new AbortController();
const handleSignal = (): void => { stop.abort(); };
process.once('SIGINT', handleSignal);
process.once('SIGTERM', handleSignal);

try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([new GetOrderFlow(connection),
    new ListOrdersFlow(connection),
    new CountOrdersFlow(connection),
    new CreateOrderFlow(connection),
    new UpdateOrderFlow(connection),
    new DeleteOrderFlow(connection),
    new GetProductFlow(connection),
    new ListProductsFlow(connection),
    new CreateProductFlow(connection),
    new UpdateProductFlow(connection),
    new DeleteProductFlow(connection)
  ]);
  await runGetOrderWorker(registry, stop.signal);
} catch {
  console.error('Shopify order Worker could not start or stopped with an error.');
  process.exitCode = 1;
} finally {
  process.off('SIGINT', handleSignal);
  process.off('SIGTERM', handleSignal);
}
