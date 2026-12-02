// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Registry } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-pagerduty';
import { ConnectionName, IncidentLookupFlow, IncidentReviewFlow } from './flow/workflow.js';
import { ListIncidentNotesFlow, ListLogEntriesFlow, GetLogEntryFlow, GetUserFlow, UpdateIncidentFlow, CreateIncidentFlow, CreateIncidentNoteFlow } from './operations.js';
import { runIncidentReviewWorker } from './worker-runtime.js';

const stop = new AbortController();
const handleSignal = (): void => { stop.abort(); };
process.once('SIGINT', handleSignal);
process.once('SIGTERM', handleSignal);
try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new IncidentReviewFlow(connection),
    new IncidentLookupFlow(connection),
    new ListIncidentNotesFlow(connection),
    new ListLogEntriesFlow(connection),
    new GetLogEntryFlow(connection),
    new GetUserFlow(connection),
    new UpdateIncidentFlow(connection),
    new CreateIncidentFlow(connection),
    new CreateIncidentNoteFlow(connection),
  ]);
  await runIncidentReviewWorker(registry, stop.signal);
} catch { console.error('PagerDuty Worker could not start or stopped with an error.'); process.exitCode = 1; }
finally { process.off('SIGINT', handleSignal); process.off('SIGTERM', handleSignal); }
