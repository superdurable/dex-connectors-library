// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { TeamsClient } from '../../src/client.js';
import { newConnection, type ListThreadRepliesInput, type ListThreadRepliesOutput, ListChannelsInputSchema, GetChannelInputSchema, ListChannelMessagesInputSchema, GetChannelMessageInputSchema, ListChatsInputSchema, GetChatInputSchema } from '../../src/index.js';
import { ConnectionName, ThreadRepliesFlow } from '../../examples/list-thread-replies/flow/workflow.js';
import {
  ListChannelsFlow,
  GetChannelFlow,
  ListChannelMessagesFlow,
  GetChannelMessageFlow,
  ListChatsFlow,
  GetChatFlow,
} from '../../examples/list-thread-replies/operations.js';

const team = 'fbe2bf47-16c8-47cf-b4a5-4b9b187c508b';
const channel = '19:4a95f7d8db4c4e7fae857bcebe0623e6@thread.tacv2';
const root = '1616989510408';

it('reads a thread through real Dex and fails an unwired provider rejection', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const requests: string[] = [];
  const server = createServer((request, response) => {
    requests.push(`${request.method} ${request.url}`);
    if (request.headers.authorization !== 'Bearer inert-teams-token') { response.writeHead(401).end(); return; }
    if (request.url?.includes('/1616989510412/replies')) {
      response.writeHead(404, { 'Content-Type': 'application/json' }).end('{"error":{"code":"NotFound"}}'); return;
    }
    if (requests.length === 1) { response.writeHead(429, { 'Retry-After': '1' }).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end('{"value":[]}');
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Teams fixture has no TCP address');
  const directory = await mkdtemp(join(tmpdir(), 'dex-teams-replies-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new TeamsClient({ endpoint: `http://127.0.0.1:${address.port}/v1.0` }, {
    resolve: async () => ({
      oauthClientId: 'inert-client-id', oauthClientSecret: new SecretString('inert-secret'),
      accessToken: new SecretString('inert-teams-token'), refreshToken: new SecretString('inert-refresh-token'),
    }),
  });
  const flow = new ThreadRepliesFlow(newConnection(provider, { provider: 'microsoft', name: ConnectionName }));
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const input: ListThreadRepliesInput = { teamId: team, channelId: channel, messageId: root };
    const successID = `teams-replies-${randomUUID()}`;
    await client.startFlow(flow, successID, input);
    const success = await client.waitForFlow(successID, 60_000);
    expect(success.status, success.errorMessage).toBe('completed');
    expect(success.singleOutput<ListThreadRepliesOutput>().replies).toEqual([]);
    const rejectedID = `teams-replies-${randomUUID()}`;
    await client.startFlow(flow, rejectedID, { teamId: team, channelId: channel, messageId: '1616989510412' });
    const rejected = await client.waitForFlow(rejectedID, 60_000);
    expect(rejected.status).toBe('failed');
    expect(rejected.errorMessage).toContain('notFound');
    expect(requests).toHaveLength(3);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 90_000);

interface ResourceScenario {
  name: string;
  operation: string;
  input: unknown;
  exchanges: {
    path: string;
    query?: Record<string, string[]>;
    body: string;
    method: string;
    status: number;
    requestBody?: unknown;
  }[];
  expected: { output: unknown };
}

it('runs all Teams operation Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../../conformance/connectors/microsoft/teams/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const cases = new Map(scenarios.map(scenario => [scenario.name, scenario]));
  const requests: ResourceScenario['exchanges'] = [];
  const provider = new TeamsClient({ endpoint: 'https://graph.microsoft.com/v1.0' }, {
    resolve: async () => ({
      oauthClientId: 'synthetic-client', oauthClientSecret: new SecretString('synthetic-secret'),
      accessToken: new SecretString('synthetic-teams-token'), refreshToken: new SecretString('synthetic-refresh'),
    }),
  }, {
    transport: { send: async request => {
      expect(request.headers?.Authorization).toBe('Bearer synthetic-teams-token');
      const url = new URL(request.url);
      const response = requests.shift();
      if (!response) throw new Error('unexpected Graph request');
      expect(url.host).toBe('graph.microsoft.com');
      expect(decodeURIComponent(url.pathname)).toBe('/v1.0' + response.path);
      expect([...url.searchParams].sort()).toEqual(Object.entries(response.query ?? {})
        .flatMap(([key, values]) => values.map(value => [key, value])).sort());
      expect(request.method).toBe('GET');
      expect(request.body).toBeUndefined();
      return { status: response.status, headers: {}, body: Buffer.from(response.body) };
    } },
  });
  const connection = newConnection(provider, { provider: 'microsoft', name: ConnectionName });
  const listChannels = new ListChannelsFlow(connection);
  const getChannel = new GetChannelFlow(connection);
  const listChannelMessages = new ListChannelMessagesFlow(connection);
  const getChannelMessage = new GetChannelMessageFlow(connection);
  const listChats = new ListChatsFlow(connection);
  const getChat = new GetChatFlow(connection);
  const registry = new Registry([
    listChannels,
    getChannel,
    listChannelMessages,
    getChannelMessage,
    listChats,
    getChat,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-teams-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, listChannels, ListChannelsInputSchema.parse, cases.get('listChannels-returnsCursor')!, requests);
    await verifyResourceFlow(client, listChannels, ListChannelsInputSchema.parse, cases.get('listChannels-paged')!, requests);
    await verifyResourceFlow(client, getChannel, GetChannelInputSchema.parse, cases.get('getChannel-success')!, requests);
    await verifyResourceFlow(client, listChannelMessages, ListChannelMessagesInputSchema.parse, cases.get('listChannelMessages-returnsCursor')!, requests);
    await verifyResourceFlow(client, listChannelMessages, ListChannelMessagesInputSchema.parse, cases.get('listChannelMessages-paged')!, requests);
    await verifyResourceFlow(client, getChannelMessage, GetChannelMessageInputSchema.parse, cases.get('getChannelMessage-success')!, requests);
    await verifyResourceFlow(client, listChats, ListChatsInputSchema.parse, cases.get('listChats-returnsCursor')!, requests, cases.get('listChats-429'));
    await verifyResourceFlow(client, listChats, ListChatsInputSchema.parse, cases.get('listChats-paged')!, requests);
    await verifyResourceFlow(client, getChat, GetChatInputSchema.parse, cases.get('getChat-success')!, requests);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyResourceFlow<Input>(
  client: Client, flow: Flow<Input>, parse: (input: unknown) => Input, scenario: ResourceScenario,
  requests: ResourceScenario['exchanges'], deferred?: ResourceScenario,
): Promise<void> {
  if (deferred) requests.push(...deferred.exchanges);
  requests.push(...scenario.exchanges);
  const flowId = 'teams-resource-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
  expect(requests).toHaveLength(0);
}
