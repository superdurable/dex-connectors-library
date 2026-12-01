// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Registry } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-microsoft-onedrive';
import { ConnectionName, GetFileFlow } from './flow/workflow.js';
import { CopyFileFlow, DeleteItemFlow, MoveItemFlow, RenameItemFlow } from './items.js';
import { runOneDriveWorker } from './worker-runtime.js';

const stop = new AbortController();
const handleSignal = (): void => { stop.abort(); };
process.once('SIGINT', handleSignal);
process.once('SIGTERM', handleSignal);

try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new GetFileFlow(connection),
    new CopyFileFlow(connection),
    new RenameItemFlow(connection),
    new MoveItemFlow(connection),
    new DeleteItemFlow(connection),
  ]);
  await runOneDriveWorker(registry, stop.signal);
} catch {
  console.error('OneDrive Worker could not start or stopped with an error.');
  process.exitCode = 1;
} finally {
  process.off('SIGINT', handleSignal);
  process.off('SIGTERM', handleSignal);
}
