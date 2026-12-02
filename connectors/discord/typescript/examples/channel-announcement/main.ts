// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Registry } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-discord';
import { ConnectionName, ChannelAnnouncementFlow } from './flow/workflow.js';
import { ListGuildMembersFlow, BanGuildMemberFlow, KickGuildMemberFlow, AddGuildMemberRoleFlow, RemoveGuildMemberRoleFlow, TimeoutGuildMemberFlow, UnbanGuildMemberFlow, ListGuildChannelsFlow, CreateGuildChannelFlow, UpdateChannelFlow, DeleteChannelFlow, GetMessageFlow, DeleteMessageFlow } from './operations.js';
import { runChannelAnnouncementWorker } from './worker-runtime.js';

const stop = new AbortController();
const handleSignal = (): void => { stop.abort(); };
process.once('SIGINT', handleSignal);
process.once('SIGTERM', handleSignal);

try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  const registry = new Registry([
    new ChannelAnnouncementFlow(connection),
    new ListGuildMembersFlow(connection),
    new BanGuildMemberFlow(connection),
    new KickGuildMemberFlow(connection),
    new AddGuildMemberRoleFlow(connection),
    new RemoveGuildMemberRoleFlow(connection),
    new TimeoutGuildMemberFlow(connection),
    new UnbanGuildMemberFlow(connection),
    new ListGuildChannelsFlow(connection),
    new CreateGuildChannelFlow(connection),
    new UpdateChannelFlow(connection),
    new DeleteChannelFlow(connection),
    new GetMessageFlow(connection),
    new DeleteMessageFlow(connection),
  ]);
  await runChannelAnnouncementWorker(registry, stop.signal);
} catch {
  console.error('Discord announcement Worker could not start or stopped with an error.');
  process.exitCode = 1;
} finally {
  process.off('SIGINT', handleSignal);
  process.off('SIGTERM', handleSignal);
}
