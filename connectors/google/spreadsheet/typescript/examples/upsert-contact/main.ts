// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Registry } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-google-sheets';
import { ConnectionName, UpsertContactFlow } from './flow/workflow.js';
import { GetSpreadsheetFlow, CreateSpreadsheetFlow, DeleteSpreadsheetFlow, CreateSheetFlow, DeleteSheetFlow, ClearValuesFlow, AppendRowFlow, UpdateRowFlow } from './operations.js';
import { runUpsertContactWorker } from './worker-runtime.js';

const stop = new AbortController();
const handleSignal = (): void => { stop.abort(); };
process.once('SIGINT', handleSignal);
process.once('SIGTERM', handleSignal);
try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new UpsertContactFlow(connection),
    new GetSpreadsheetFlow(connection),
    new CreateSpreadsheetFlow(connection),
    new DeleteSpreadsheetFlow(connection),
    new CreateSheetFlow(connection),
    new DeleteSheetFlow(connection),
    new ClearValuesFlow(connection),
    new AppendRowFlow(connection),
    new UpdateRowFlow(connection),
  ]);
  await runUpsertContactWorker(registry, stop.signal);
} catch {
  console.error('Google Sheets contact Worker could not start or stopped with an error.');
  process.exitCode = 1;
} finally {
  process.off('SIGINT', handleSignal);
  process.off('SIGTERM', handleSignal);
}
