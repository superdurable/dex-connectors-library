// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Registry } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-brevo';
import { ConnectionName, ContactSyncFlow } from './flow/workflow.js';
import { CreateContactFlow, ListContactsFlow, UpdateContactFlow, DeleteContactFlow, ListAttributesFlow, CreateAttributeFlow, UpdateAttributeFlow, DeleteAttributeFlow, ListSendersFlow, CreateSenderFlow, UpdateSenderFlow, DeleteSenderFlow, SendEmailFlow, SendTemplateEmailFlow } from './operations.js';
import { runContactSyncWorker } from './worker-runtime.js';

const stop = new AbortController();
const handleSignal = (): void => { stop.abort(); };
process.once('SIGINT', handleSignal);
process.once('SIGTERM', handleSignal);

try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  await runContactSyncWorker(new Registry([
    new ContactSyncFlow(connection),
    new CreateContactFlow(connection),
    new ListContactsFlow(connection),
    new UpdateContactFlow(connection),
    new DeleteContactFlow(connection),
    new ListAttributesFlow(connection),
    new CreateAttributeFlow(connection),
    new UpdateAttributeFlow(connection),
    new DeleteAttributeFlow(connection),
    new ListSendersFlow(connection),
    new CreateSenderFlow(connection),
    new UpdateSenderFlow(connection),
    new DeleteSenderFlow(connection),
    new SendEmailFlow(connection),
    new SendTemplateEmailFlow(connection),
  ]), stop.signal);
} catch {
  console.error('Brevo contact Worker could not start or stopped with an error.');
  process.exitCode = 1;
}
