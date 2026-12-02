// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Registry } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-microsoft-teams';
import { ConnectionName, ThreadRepliesFlow } from './flow/workflow.js';
import { ListChannelsFlow, GetChannelFlow, ListChannelMessagesFlow, GetChannelMessageFlow, ListChatsFlow, GetChatFlow } from './operations.js';
import { runThreadRepliesWorker } from './worker-runtime.js';

const stop = new AbortController();
const handleSignal = (): void => { stop.abort(); };
process.once('SIGINT', handleSignal);
process.once('SIGTERM', handleSignal);
try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new ThreadRepliesFlow(connection),
    new ListChannelsFlow(connection),
    new GetChannelFlow(connection),
    new ListChannelMessagesFlow(connection),
    new GetChannelMessageFlow(connection),
    new ListChatsFlow(connection),
    new GetChatFlow(connection),
  ]);
  await runThreadRepliesWorker(registry, stop.signal);
} catch {
  console.error('Microsoft Teams thread-reply Worker could not start or stopped with an error.');
  process.exitCode = 1;
} finally {
  process.off('SIGINT', handleSignal);
  process.off('SIGTERM', handleSignal);
}
