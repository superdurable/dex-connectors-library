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
import { IterableClient } from '../../src/client.js';
import { newConnection, type UserIdentity, type Credentials, GetUserByIDInputSchema, TrackEventInputSchema, SubscribeUserToListInputSchema, UnsubscribeUserFromListInputSchema, UpsertUserInputSchema, DeleteUserInputSchema } from '../../src/index.js';
import { ConnectionName, UserInspectionFlow } from '../../examples/user-inspection/flow.js';
import {
  GetUserByIDFlow,
  TrackEventFlow,
  SubscribeUserToListFlow,
  UnsubscribeUserFromListFlow,
  UpsertUserFlow,
  DeleteUserFlow,
} from '../../examples/user-inspection/operations.js';

it('retries a provider 503 and persists the user through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const email = 'user@example.com';
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers['api-key'] !== 'sample-iterable-api-key') { response.writeHead(401).end(); return; }
    if (request.url !== `/api/users/${encodeURIComponent(email)}`) { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({
      user: { email, userId: 'example-user-id' },
    }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Iterable fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-iterable-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { apiKey: new SecretString('sample-iterable-api-key') };
  const provider = new IterableClient({ baseUrl: `http://127.0.0.1:${address.port}/api` }, {
    resolve: async () => credentials,
  });
  const connection = newConnection(provider, { provider: 'iterable', name: ConnectionName });
  const flow = new UserInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `iterable-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { email });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<UserIdentity>().email).toBe(email);
    expect(result.singleOutput<UserIdentity>().userId).toBe('example-user-id');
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
    requestBody?: unknown;
  }[];
  expected: { output: unknown };
}

it('runs all Iterable operation Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../conformance/connectors/iterable/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const operations: Record<string, string> = {'getUserByID': 'found', 'trackEvent': 'tracked', 'subscribeUserToList': 'subscribed', 'unsubscribeUserFromList': 'unsubscribed', 'upsertUser': 'updated', 'deleteUser': 'deleted'};
  const cases = new Map(scenarios.filter(scenario =>
    scenario.name === scenario.operation + '-' + operations[scenario.operation],
  ).map(scenario => [
    'Iterable' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => [scenario.exchanges[0]!.method + ' ' + scenario.exchanges[0]!.path, scenario.exchanges[0]!]));
  const eventIds: string[] = [];
  const provider = new IterableClient({ baseUrl: 'http://127.0.0.1:12345/api' }, {
    resolve: async () => ({ apiKey: new SecretString('synthetic-api-key') }),
  }, {
    send: async request => {
      expect(request.headers?.['Api-Key']).toBe('synthetic-api-key');
      const url = new URL(request.url);
      const path = decodeURIComponent(url.pathname).slice('/api'.length);
      const response = replies.get(request.method + ' ' + path);
      if (!response) throw new Error('no Go fixture for ' + path);
      expect(Object.fromEntries(url.searchParams)).toEqual(Object.fromEntries(
        Object.entries(response.query ?? {}).map(([name, values]) => [name, values[0]]),
      ));
      if (request.method === 'POST') {
        expect(request.headers?.['Content-Type']).toBe('application/json');
        const submitted = JSON.parse(Buffer.from(request.body ?? []).toString()) as Record<string, unknown>;
        const expected = { ...response.requestBody as Record<string, unknown> };
        if (path === '/events/track') {
          const eventId = submitted.id;
          if (typeof eventId !== 'string' || !eventId) throw new Error('event ID is required');
          eventIds.push(eventId);
          delete submitted.id;
          delete expected.id;
        }
        expect(submitted).toEqual(expected);
      }
      if (path === '/events/track' && eventIds.length === 1) return { status: 500, headers: {}, body: new Uint8Array() };
      return { status: response.status, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'iterable', name: ConnectionName });
  const getUserByID = new GetUserByIDFlow(connection);
  const trackEvent = new TrackEventFlow(connection);
  const subscribeUserToList = new SubscribeUserToListFlow(connection);
  const unsubscribeUserFromList = new UnsubscribeUserFromListFlow(connection);
  const upsertUser = new UpsertUserFlow(connection);
  const deleteUser = new DeleteUserFlow(connection);
  const registry = new Registry([
    getUserByID,
    trackEvent,
    subscribeUserToList,
    unsubscribeUserFromList,
    upsertUser,
    deleteUser,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-iterable-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, getUserByID, GetUserByIDInputSchema.parse, cases);
    await verifyResourceFlow(client, trackEvent, TrackEventInputSchema.parse, cases);
    await verifyResourceFlow(client, subscribeUserToList, SubscribeUserToListInputSchema.parse, cases);
    await verifyResourceFlow(client, unsubscribeUserFromList, UnsubscribeUserFromListInputSchema.parse, cases);
    await verifyResourceFlow(client, upsertUser, UpsertUserInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteUser, DeleteUserInputSchema.parse, cases);
    expect(eventIds).toHaveLength(2);
    expect(eventIds[0]).toBe(eventIds[1]);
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
  const flowId = 'iterable-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
