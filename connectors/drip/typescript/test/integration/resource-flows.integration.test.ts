// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { DripClient } from '../../src/client.js';
import { exactIntegerJSONCodec, parseExactIntegerJSON, newConnection, CampaignIdentityInputSchema, DeleteSubscriberInputSchema, ListCampaignSubscribersInputSchema, ListCampaignsInputSchema, ListSubscribersInputSchema, SubscribeToCampaignInputSchema, SubscriberCampaignIdentityInputSchema, SubscriberIdentityInputSchema, UpsertSubscriberInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/account-discovery/flow.js';
import { ListCampaignsFlow, GetCampaignFlow, ActivateCampaignFlow, PauseCampaignFlow, ListCampaignSubscribersFlow, ListSubscriberCampaignSubscriptionsFlow, SubscribeToCampaignFlow, RemoveSubscriberFromCampaignFlow, UnsubscribeSubscriberFromAllFlow, ListSubscribersFlow, UpsertSubscriberFlow, DeleteSubscriberFlow } from '../../examples/account-discovery/operations.js';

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

it('runs Drip Flows and checks membership state before retrying an ambiguous subscription', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/drip/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set(
[
    "listCampaigns-listed",
    "getCampaign-found",
    "activateCampaign-already-active",
    "pauseCampaign-already-paused",
    "listCampaignSubscribers-success",
    "listSubscriberCampaignSubscriptions-success",
    "subscribeToCampaign-success",
    "removeSubscriberFromCampaign-success",
    "unsubscribeSubscriberFromAll-success",
    "listSubscribers-exact-pagination",
    "upsertSubscriber-success",
    "deleteSubscriber-success"
]
  );
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const pending: ResourceScenario['exchanges'] = [];
  const provider = new DripClient({ baseUrl: 'http://127.0.0.1:12345/v2' }, {
    resolve: async () => ({ apiKey: new SecretString('test-token') }),
  }, {
    send: async request => {
      const response = pending.shift();
      if (!response) throw new TypeError('no Drip fixture for this request');
      const url = new URL(request.url);
      expect(request.method).toBe(response.method);
      expect(decodeURIComponent(url.pathname)).toBe('/v2' + response.path);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body = request.body ? parseExactIntegerJSON(Buffer.from(request.body).toString()) : undefined;
      expect(body).toEqual(response.requestBody);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      expect(headers.get('idempotency-key')).toBeUndefined();
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'drip', name: ConnectionName });
  const listCampaigns = new ListCampaignsFlow(connection);
  const getCampaign = new GetCampaignFlow(connection);
  const activateCampaign = new ActivateCampaignFlow(connection);
  const pauseCampaign = new PauseCampaignFlow(connection);
  const listCampaignSubscribers = new ListCampaignSubscribersFlow(connection);
  const listSubscriberCampaignSubscriptions = new ListSubscriberCampaignSubscriptionsFlow(connection);
  const subscribeToCampaign = new SubscribeToCampaignFlow(connection);
  const removeSubscriberFromCampaign = new RemoveSubscriberFromCampaignFlow(connection);
  const unsubscribeSubscriberFromAll = new UnsubscribeSubscriberFromAllFlow(connection);
  const listSubscribers = new ListSubscribersFlow(connection);
  const upsertSubscriber = new UpsertSubscriberFlow(connection);
  const deleteSubscriber = new DeleteSubscriberFlow(connection);
  const registry = new Registry([listCampaigns, getCampaign, activateCampaign, pauseCampaign, listCampaignSubscribers, listSubscriberCampaignSubscriptions, subscribeToCampaign, removeSubscriberFromCampaign, unsubscribeSubscriberFromAll, listSubscribers, upsertSubscriber, deleteSubscriber]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-drip-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, listCampaigns, ListCampaignsInputSchema.parse, cases.get('listCampaigns')!, pending);
    await verifyFlow(client, getCampaign, CampaignIdentityInputSchema.parse, cases.get('getCampaign')!, pending);
    await verifyFlow(client, activateCampaign, CampaignIdentityInputSchema.parse, cases.get('activateCampaign')!, pending);
    await verifyFlow(client, pauseCampaign, CampaignIdentityInputSchema.parse, cases.get('pauseCampaign')!, pending);
    await verifyFlow(client, listCampaignSubscribers, ListCampaignSubscribersInputSchema.parse, cases.get('listCampaignSubscribers')!, pending);
    await verifyFlow(client, listSubscriberCampaignSubscriptions, SubscriberIdentityInputSchema.parse, cases.get('listSubscriberCampaignSubscriptions')!, pending);
    const firstSend = cases.get('subscribeToCampaign')!.exchanges[0]!;
    const missingSubscriber = scenarios.find(scenario => scenario.name === 'subscribeToCampaign-uncertain-cap')!.exchanges[0]!;
    pending.push({ ...firstSend, status: 500, headers: {}, body: '' }, missingSubscriber);
    await verifyFlow(client, subscribeToCampaign, SubscribeToCampaignInputSchema.parse, cases.get('subscribeToCampaign')!, pending);
    await verifyFlow(client, removeSubscriberFromCampaign, SubscriberCampaignIdentityInputSchema.parse, cases.get('removeSubscriberFromCampaign')!, pending);
    await verifyFlow(client, unsubscribeSubscriberFromAll, SubscriberIdentityInputSchema.parse, cases.get('unsubscribeSubscriberFromAll')!, pending);
    await verifyFlow(client, listSubscribers, ListSubscribersInputSchema.parse, cases.get('listSubscribers')!, pending);
    await verifyFlow(client, upsertSubscriber, UpsertSubscriberInputSchema.parse, cases.get('upsertSubscriber')!, pending);
    await verifyFlow(client, deleteSubscriber, DeleteSubscriberInputSchema.parse, cases.get('deleteSubscriber')!, pending);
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
  const flowID = `drip-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput(exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
  expect(pending).toHaveLength(0);
}
