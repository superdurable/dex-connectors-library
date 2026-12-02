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
import { BrazeClient } from '../../src/client.js';
import { newConnection, UpdateUserProfileInputSchema, DeleteUserProfileInputSchema, ListCampaignsInputSchema, ListCanvasesInputSchema, ListSegmentsInputSchema, TriggerCampaignSendInputSchema, TriggerCanvasSendInputSchema, type UserProfile, type Credentials } from '../../src/index.js';
import { ConnectionName, ProfileInspectionFlow } from '../../examples/profile-inspection/flow.js';
import { UpdateUserProfileFlow, DeleteUserProfileFlow, ListCampaignsFlow, ListCanvasesFlow, ListSegmentsFlow, TriggerCampaignSendFlow, TriggerCanvasSendFlow } from '../../examples/profile-inspection/operations.js';

it('retries a provider 503 and persists the profile through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const externalId = 'sample-user-1';
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Bearer sample-rest-key') { response.writeHead(401).end(); return; }
    if (request.url !== '/users/export/ids') { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({
      message: 'success', users: [{ external_id: externalId, email: 'reader@example.com' }],
    }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Braze fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-braze-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { restApiKey: new SecretString('sample-rest-key') };
  const provider = new BrazeClient({ baseUrl: `http://127.0.0.1:${address.port}` }, {
    resolve: async () => credentials,
  });
  const connection = newConnection(provider, { provider: 'braze', name: ConnectionName });
  const flow = new ProfileInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `braze-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { externalId });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<UserProfile>().externalId).toBe(externalId);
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
    requestHeaders: Record<string, string[]>;
  }[];
  expected: { output: unknown };
}

it('runs all Braze operation Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../conformance/connectors/braze/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const operations = new Set(['updateUserProfile', 'deleteUserProfile', 'listCampaigns', 'listCanvases', 'listSegments', 'triggerCampaignSend', 'triggerCanvasSend']);
  const cases = new Map(scenarios.filter(scenario =>
    operations.has(scenario.operation) && scenario.name === scenario.operation + '-success',
  ).map(scenario => [
    'Braze' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  const received: string[] = [];
  const provider = new BrazeClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ restApiKey: new SecretString('sample-rest-key') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${url.pathname}`;
      const response = replies.get(target);
      if (!response) throw new Error('no Go fixture for ' + url.pathname);
      for (const [header, values] of Object.entries(response.requestHeaders)) expect(request.headers?.[header]).toBe(values[0]);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body: unknown = request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined;
      expect(body).toEqual(response.requestBody);
      received.push(target);
      if (target === 'POST /campaigns/trigger/send' && received.filter(item => item === target).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'braze', name: ConnectionName });
  const updateUserProfile = new UpdateUserProfileFlow(connection);
  const deleteUserProfile = new DeleteUserProfileFlow(connection);
  const listCampaigns = new ListCampaignsFlow(connection);
  const listCanvases = new ListCanvasesFlow(connection);
  const listSegments = new ListSegmentsFlow(connection);
  const triggerCampaignSend = new TriggerCampaignSendFlow(connection);
  const triggerCanvasSend = new TriggerCanvasSendFlow(connection);
  const registry = new Registry([
    updateUserProfile,
    deleteUserProfile,
    listCampaigns,
    listCanvases,
    listSegments,
    triggerCampaignSend,
    triggerCanvasSend,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-braze-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, updateUserProfile, UpdateUserProfileInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteUserProfile, DeleteUserProfileInputSchema.parse, cases);
    await verifyResourceFlow(client, listCampaigns, ListCampaignsInputSchema.parse, cases);
    await verifyResourceFlow(client, listCanvases, ListCanvasesInputSchema.parse, cases);
    await verifyResourceFlow(client, listSegments, ListSegmentsInputSchema.parse, cases);
    await verifyResourceFlow(client, triggerCampaignSend, TriggerCampaignSendInputSchema.parse, cases);
    await verifyResourceFlow(client, triggerCanvasSend, TriggerCanvasSendInputSchema.parse, cases);
    expect(received.sort()).toEqual([...replies.keys(), 'POST /campaigns/trigger/send'].sort());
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
  const flowId = 'braze-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
