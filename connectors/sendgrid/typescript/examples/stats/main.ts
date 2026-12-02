// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Registry } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-sendgrid';
import { ConnectionName, GetStatsFlow } from './flow/workflow.js';
import { runSendGridWorker } from './worker-runtime.js';
import { GetContactFlow, SearchContactsFlow, ListContactsFlow, UpsertContactFlow, DeleteContactFlow, GetListFlow, ListListsFlow, UpdateListFlow, DeleteListFlow, CreateListFlow, SendMailFlow } from './operations.js';

const stop = new AbortController();
const handleSignal = (): void => { stop.abort(); };
process.once('SIGINT', handleSignal);
process.once('SIGTERM', handleSignal);

try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([new GetStatsFlow(connection),
    new GetContactFlow(connection),
    new SearchContactsFlow(connection),
    new ListContactsFlow(connection),
    new UpsertContactFlow(connection),
    new DeleteContactFlow(connection),
    new GetListFlow(connection),
    new ListListsFlow(connection),
    new UpdateListFlow(connection),
    new DeleteListFlow(connection),
    new CreateListFlow(connection),
    new SendMailFlow(connection)
  ]);
  await runSendGridWorker(registry, stop.signal);
} catch {
  console.error('SendGrid stats Worker could not start or stopped with an error.');
  process.exitCode = 1;
} finally {
  process.off('SIGINT', handleSignal);
  process.off('SIGTERM', handleSignal);
}
