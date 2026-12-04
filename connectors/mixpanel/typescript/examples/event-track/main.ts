// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-mixpanel';
import { ConnectionName, EventTrackFlow } from './flow/workflow.js';
import { runEventTrackWorker } from './worker-runtime.js';

import { ExportEventsFlow } from '../event-export/flow.js';
import { ProfileQueryFlow } from '../profile-query/flow.js';
import { SavedCohortsFlow } from '../saved-cohorts/flow.js';

const stop = new AbortController();
const handleSignal = (): void => { stop.abort(); };
process.once('SIGINT', handleSignal);
process.once('SIGTERM', handleSignal);
try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  await runEventTrackWorker(new EventTrackFlow(connection), stop.signal, new ExportEventsFlow(connection), new ProfileQueryFlow(connection), new SavedCohortsFlow(connection));
} catch {
  console.error('Mixpanel event Worker could not start or stopped with an error.');
  process.exitCode = 1;
} finally {
  process.off('SIGINT', handleSignal);
  process.off('SIGTERM', handleSignal);
}
