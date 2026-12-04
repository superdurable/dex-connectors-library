// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { UpstashRedisClient } from '../../src/client.js';
import { newConnection, SetKeyInputSchema, DeleteKeyInputSchema, ListKeysInputSchema, GetListLengthInputSchema, GetInfoInputSchema, PushListItemInputSchema, PublishMessageInputSchema, type KeyLookup, type Credentials } from '../../src/index.js';
import { ConnectionName, KeyLookupFlow } from '../../examples/key-lookup/flow.js';
import { SetKeyFlow, DeleteKeyFlow, ListKeysFlow, GetListLengthFlow, GetInfoFlow, PushListItemFlow, PublishMessageFlow } from '../../examples/key-lookup/operations.js';

it('retries a provider 503 and persists the key value through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const key = 'sample:key';
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Bearer sample-redis-token') { response.writeHead(401).end(); return; }
    if (request.method !== 'POST' || request.url !== '/') { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({ result: 'example' }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Upstash Redis fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-redis-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { restToken: new SecretString('sample-redis-token') };
  const provider = new UpstashRedisClient({ baseUrl: `http://127.0.0.1:${address.port}` }, {
    resolve: async () => credentials,
  });
  const connection = newConnection(provider, { provider: 'upstash-redis', name: ConnectionName });
  const flow = new KeyLookupFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `redis-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { key });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<KeyLookup>().value).toBe('example');
    expect(attempts).toBe(2);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);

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
    requestBody: [string, ...(string | number)[]];
    requestHeaders: Record<string, string[]>;
  }[];
  expected: { output: unknown };
}

it('runs all UpstashRedis operation Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../../conformance/connectors/upstash/redis/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const branches: Record<string, string> = {"setKey": "set", "deleteKey": "deleted", "listKeys": "listed", "getListLength": "found", "getInfo": "found", "pushListItem": "pushed", "publishMessage": "published"};
  const cases = new Map(scenarios.filter(scenario =>
    scenario.name === scenario.operation + '-' + branches[scenario.operation],
  ).map(scenario => [
    'UpstashRedis' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [exchange.requestBody[0], exchange];
  }));
  const received: string[] = [];
  const provider = new UpstashRedisClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ restToken: new SecretString('sample-redis-token') }),
  }, {
    send: async request => {
      const args = JSON.parse(Buffer.from(request.body ?? []).toString()) as [string, ...(string | number)[]];
      const [command] = args;
      const response = replies.get(command);
      if (!response) throw new Error('no Go fixture for Redis command');
      expect(request.method).toBe(response.method);
      expect(new URL(request.url).pathname).toBe(response.path);
      for (const [header, values] of Object.entries(response.requestHeaders)) expect(request.headers?.[header]).toBe(values[0]);
      expect(args).toEqual(response.requestBody);
      received.push(command);
      if (command === 'LPUSH' && received.filter(item => item === 'LPUSH').length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'upstash-redis', name: ConnectionName });
  const setKey = new SetKeyFlow(connection);
  const deleteKey = new DeleteKeyFlow(connection);
  const listKeys = new ListKeysFlow(connection);
  const getListLength = new GetListLengthFlow(connection);
  const getInfo = new GetInfoFlow(connection);
  const pushListItem = new PushListItemFlow(connection);
  const publishMessage = new PublishMessageFlow(connection);
  const registry = new Registry([
    setKey,
    deleteKey,
    listKeys,
    getListLength,
    getInfo,
    pushListItem,
    publishMessage,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-upstash-redis-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, setKey, SetKeyInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteKey, DeleteKeyInputSchema.parse, cases);
    await verifyResourceFlow(client, listKeys, ListKeysInputSchema.parse, cases);
    await verifyResourceFlow(client, getListLength, GetListLengthInputSchema.parse, cases);
    await verifyResourceFlow(client, getInfo, GetInfoInputSchema.parse, cases);
    await verifyResourceFlow(client, pushListItem, PushListItemInputSchema.parse, cases);
    await verifyResourceFlow(client, publishMessage, PublishMessageInputSchema.parse, cases);
    expect(received.sort()).toEqual([...replies.keys(), 'LPUSH'].sort());
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyResourceFlow<Input>(
  client: Client, flow: Flow<Input>, parse: (input: unknown) => Input, cases: Map<string, ResourceScenario>,
): Promise<void> {
  const scenario = cases.get(flow.getFlowType());
  if (!scenario) throw new Error('no Go fixture for ' + flow.getFlowType());
  const flowId = 'upstash-redis-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
