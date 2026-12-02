// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-front';
import { ConnectionName, FindContactByEmailFlow } from './flow/workflow.js';
import {
  GetContactFlow,
  ListContactsFlow,
  ListInboxesFlow,
  ListTagsFlow,
  ListTeammatesFlow,
  GetMessageFlow,
  ListConversationMessagesFlow,
  ListConversationCommentsFlow,
  SendNewMessageFlow,
} from './operations.js';
import { runFrontWorker } from './worker-runtime.js';

const stop = new AbortController();
const handleSignal = (): void => { stop.abort(); };
process.once('SIGINT', handleSignal);
process.once('SIGTERM', handleSignal);

try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  await runFrontWorker([
    new FindContactByEmailFlow(connection),
    new GetContactFlow(connection),
    new ListContactsFlow(connection),
    new ListInboxesFlow(connection),
    new ListTagsFlow(connection),
    new ListTeammatesFlow(connection),
    new GetMessageFlow(connection),
    new ListConversationMessagesFlow(connection),
    new ListConversationCommentsFlow(connection),
    new SendNewMessageFlow(connection),
  ], stop.signal);
} catch {
  console.error('Front example Worker could not start or stopped with an error.');
  process.exitCode = 1;
} finally {
  process.off('SIGINT', handleSignal);
  process.off('SIGTERM', handleSignal);
}
