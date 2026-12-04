// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-close';
import { ConnectionName, CloseLookupFlow } from './flow/workflow.js';
import { runCloseLookupWorker } from './worker-runtime.js';

import { ContactInspectionFlow } from './flow/contact-inspection.js';
import { TaskInspectionFlow } from './flow/task-inspection.js';
import { NoteInspectionFlow } from './flow/note-inspection.js';
import { EmailInspectionFlow } from './flow/email-inspection.js';
import { SMSInspectionFlow } from './flow/sms-inspection.js';
import { MeetingInspectionFlow } from './flow/meeting-inspection.js';

import { SalesActivityFlow } from './flow/sales-activity.js';
import { CreateRecordFlow } from './flow/create-record.js';
import { SendDraftFlow } from './flow/send-draft.js';
import { ResourceUpdateFlow } from './flow/resource-update.js';
import { ResourceDeletionFlow } from './flow/resource-deletion.js';

const stop = new AbortController();
const handleSignal = (): void => {
  stop.abort();
};
process.once('SIGINT', handleSignal);
process.once('SIGTERM', handleSignal);
try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  await runCloseLookupWorker(new CloseLookupFlow(connection), stop.signal, [
    new ContactInspectionFlow(connection),
    new TaskInspectionFlow(connection),
    new NoteInspectionFlow(connection),
    new EmailInspectionFlow(connection),
    new SMSInspectionFlow(connection),
    new MeetingInspectionFlow(connection),
    new ResourceDeletionFlow(connection),
    new ResourceUpdateFlow(connection),
    new CreateRecordFlow(connection),
    new SalesActivityFlow(connection),
    new SendDraftFlow(connection),
  ]);
} catch {
  console.error('Close lookup Worker could not start or stopped with an error.');
  process.exitCode = 1;
} finally {
  process.off('SIGINT', handleSignal);
  process.off('SIGTERM', handleSignal);
}
