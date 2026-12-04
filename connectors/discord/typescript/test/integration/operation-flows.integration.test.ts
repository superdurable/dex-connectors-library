// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, jsonCodec, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { DiscordClient } from '../../src/client.js';
import { newConnection, BanGuildMemberInputSchema, CreateGuildChannelInputSchema, DeleteChannelInputSchema, DeleteMessageInputSchema, GetMessageInputSchema, GuildMemberRoleInputSchema, KickGuildMemberInputSchema, ListGuildChannelsInputSchema, ListGuildMembersInputSchema, TimeoutGuildMemberInputSchema, UnbanGuildMemberInputSchema, UpdateChannelInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/channel-announcement/flow/workflow.js';
import { ListGuildMembersFlow, BanGuildMemberFlow, KickGuildMemberFlow, AddGuildMemberRoleFlow, RemoveGuildMemberRoleFlow, TimeoutGuildMemberFlow, UnbanGuildMemberFlow, ListGuildChannelsFlow, CreateGuildChannelFlow, UpdateChannelFlow, DeleteChannelFlow, GetMessageFlow, DeleteMessageFlow } from '../../examples/channel-announcement/operations.js';

interface ResourceScenario {
  name: string;
  operation: string;
  input: unknown;
  expected: { output: unknown };
  exchanges: {
    method: string;
    path: string;
    query?: Record<string, string[]>;
    requestHeaders: Record<string, string[]>;
    requestBody?: unknown;
    status: number;
    headers: Record<string, string[]>;
    body: string;
  }[];
}

it('runs Discord Flows with channel creation read-back', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/discord/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'listGuildMembers-success',
    'banGuildMember-success',
    'kickGuildMember-success',
    'addGuildMemberRole-success',
    'removeGuildMemberRole-success',
    'timeoutGuildMember-equivalent-instant',
    'unbanGuildMember-success',
    'listGuildChannels-success',
    'createGuildChannel-recover-by-id',
    'updateChannel-clear-topic',
    'deleteChannel-success',
    'getMessage-success',
    'deleteMessage-success',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const pending: ResourceScenario['exchanges'] = [];
  const provider = new DiscordClient({ endpoint: 'http://127.0.0.1:12345/api/v10' }, {
    resolve: async () => ({ botToken: new SecretString('MTAxTESTbot.token-part.0123456789abcdef') }),
  }, {
    send: async request => {
      const response = pending.shift();
      if (!response) throw new TypeError('no Discord fixture for this request');
      const url = new URL(request.url);
      expect(request.method).toBe(response.method);
      expect(decodeURIComponent(url.pathname)).toBe('/api/v10' + response.path);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body = request.body ? Buffer.from(request.body).toString() : '';
      expect(body ? JSON.parse(body) : undefined).toEqual(response.requestBody);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      expect(headers.get('idempotency-key')).toBeUndefined();
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'discord', name: ConnectionName });
  const listGuildMembers = new ListGuildMembersFlow(connection);
  const banGuildMember = new BanGuildMemberFlow(connection);
  const kickGuildMember = new KickGuildMemberFlow(connection);
  const addGuildMemberRole = new AddGuildMemberRoleFlow(connection);
  const removeGuildMemberRole = new RemoveGuildMemberRoleFlow(connection);
  const timeoutGuildMember = new TimeoutGuildMemberFlow(connection);
  const unbanGuildMember = new UnbanGuildMemberFlow(connection);
  const listGuildChannels = new ListGuildChannelsFlow(connection);
  const createGuildChannel = new CreateGuildChannelFlow(connection);
  const updateChannel = new UpdateChannelFlow(connection);
  const deleteChannel = new DeleteChannelFlow(connection);
  const getMessage = new GetMessageFlow(connection);
  const deleteMessage = new DeleteMessageFlow(connection);
  const registry = new Registry([
    listGuildMembers,
    banGuildMember,
    kickGuildMember,
    addGuildMemberRole,
    removeGuildMemberRole,
    timeoutGuildMember,
    unbanGuildMember,
    listGuildChannels,
    createGuildChannel,
    updateChannel,
    deleteChannel,
    getMessage,
    deleteMessage
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-discord-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, listGuildMembers, ListGuildMembersInputSchema.parse, cases.get('listGuildMembers')!, pending);
    await verifyFlow(client, banGuildMember, BanGuildMemberInputSchema.parse, cases.get('banGuildMember')!, pending);
    await verifyFlow(client, kickGuildMember, KickGuildMemberInputSchema.parse, cases.get('kickGuildMember')!, pending);
    await verifyFlow(client, addGuildMemberRole, GuildMemberRoleInputSchema.parse, cases.get('addGuildMemberRole')!, pending);
    await verifyFlow(client, removeGuildMemberRole, GuildMemberRoleInputSchema.parse, cases.get('removeGuildMemberRole')!, pending);
    await verifyFlow(client, timeoutGuildMember, TimeoutGuildMemberInputSchema.parse, cases.get('timeoutGuildMember')!, pending);
    await verifyFlow(client, unbanGuildMember, UnbanGuildMemberInputSchema.parse, cases.get('unbanGuildMember')!, pending);
    await verifyFlow(client, listGuildChannels, ListGuildChannelsInputSchema.parse, cases.get('listGuildChannels')!, pending);
    await verifyFlow(client, createGuildChannel, CreateGuildChannelInputSchema.parse, cases.get('createGuildChannel')!, pending);
    await verifyFlow(client, updateChannel, UpdateChannelInputSchema.parse, cases.get('updateChannel')!, pending);
    await verifyFlow(client, deleteChannel, DeleteChannelInputSchema.parse, cases.get('deleteChannel')!, pending);
    await verifyFlow(client, getMessage, GetMessageInputSchema.parse, cases.get('getMessage')!, pending);
    await verifyFlow(client, deleteMessage, DeleteMessageInputSchema.parse, cases.get('deleteMessage')!, pending);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario,
  pending: ResourceScenario['exchanges']) {
  pending.push(...scenario.exchanges);
  const flowID = `discord-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput(jsonCodec<unknown>())).toEqual(scenario.expected.output);
  expect(pending).toHaveLength(0);
}
