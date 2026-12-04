// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-paypal';
import { ConnectionName, ResourceReadFlow } from './flow/workflow.js';
import { CancelPayoutItemFlow, CreatePayoutBatchFlow, GetPayoutBatchFlow, GetPayoutItemFlow } from './flow/management.js';
import { runPayPalWorker } from './worker-runtime.js';

const stop = new AbortController();
const handleSignal = (): void => { stop.abort(); };
process.once('SIGINT', handleSignal);
process.once('SIGTERM', handleSignal);
try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  await runPayPalWorker([
    new ResourceReadFlow(connection), new GetPayoutBatchFlow(connection), new GetPayoutItemFlow(connection),
    new CreatePayoutBatchFlow(connection), new CancelPayoutItemFlow(connection),
  ], stop.signal);
} catch {
  console.error('PayPal resource-read Worker could not start or stopped with an error.');
  process.exitCode = 1;
} finally {
  process.off('SIGINT', handleSignal);
  process.off('SIGTERM', handleSignal);
}
