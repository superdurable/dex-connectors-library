// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-supabase';
import { ConnectionName, SelectRowsFlow } from './flow/workflow.js';
import { RowLifecycleFlow, RowLookupFlow } from './flow/lifecycle.js';
import { runSupabaseWorker } from './worker-runtime.js';

const stop = new AbortController();
const handleSignal = (): void => { stop.abort(); };
process.once('SIGINT', handleSignal);
process.once('SIGTERM', handleSignal);

try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  await runSupabaseWorker([new SelectRowsFlow(connection), new RowLookupFlow(connection), new RowLifecycleFlow(connection)], stop.signal);
} catch {
  console.error('Supabase select Worker could not start or stopped with an error.');
  process.exitCode = 1;
} finally {
  process.off('SIGINT', handleSignal);
  process.off('SIGTERM', handleSignal);
}
