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
import { TikTokClient } from '../../src/client.js';
import { newConnection, CreateAdInputSchema, UpdateAdInputSchema, CreateAdgroupInputSchema, UpdateAdgroupInputSchema, CreateCampaignInputSchema, UpdateCampaignInputSchema, UpdateCampaignStatusInputSchema, UpdateAdgroupStatusInputSchema, UpdateAdStatusInputSchema, ListAdgroupsInputSchema, ListAdsInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/campaign-discovery/flow.js';
import { CreateAdFlow, UpdateAdFlow, CreateAdgroupFlow, UpdateAdgroupFlow, CreateCampaignFlow, UpdateCampaignFlow, UpdateCampaignStatusFlow, UpdateAdgroupStatusFlow, UpdateAdStatusFlow, ListAdgroupsFlow, ListAdsFlow } from '../../examples/campaign-discovery/operations.js';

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

it('runs TikTok resource Flows through a Dex Worker and retries creation', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/tiktok/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'createAd-success',
    'updateAd-success',
    'createAdgroup-success',
    'updateAdgroup-success',
    'createCampaign-success',
    'updateCampaign-success',
    'updateCampaignStatus-updated',
    'updateAdgroupStatus-updated',
    'updateAdStatus-updated',
    'listAdgroups-listed',
    'listAds-listed',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} /open_api/v1.3${exchange.path}`, exchange];
  }));
  const createTargets = new Set(['campaign', 'adgroup', 'ad'].map(resource => 'POST /open_api/v1.3/' + resource + '/create/'));
  const received: string[] = [];
  const provider = new TikTokClient({ baseUrl: 'http://127.0.0.1:12345/open_api/v1.3' }, {
    resolve: async () => ({ accessToken: new SecretString('sample-tiktok-token') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${decodeURIComponent(url.pathname)}`;
      const response = replies.get(target);
      if (!response) throw new Error('no TikTok fixture for ' + url.pathname);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body: unknown = request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined;
      expect(body).toEqual(response.requestBody);
      expect(headers.get('idempotency-key')).toBeUndefined();
      received.push(target);
      if (createTargets.has(target) && received.filter(item => item === target).length === 1) {
        if (target.endsWith('/campaign/create/')) return { status: 200, headers: {}, body: Buffer.from('{"code":40100}') };
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'tiktok-business', name: ConnectionName });
  const createAd = new CreateAdFlow(connection);
  const updateAd = new UpdateAdFlow(connection);
  const createAdgroup = new CreateAdgroupFlow(connection);
  const updateAdgroup = new UpdateAdgroupFlow(connection);
  const createCampaign = new CreateCampaignFlow(connection);
  const updateCampaign = new UpdateCampaignFlow(connection);
  const updateCampaignStatus = new UpdateCampaignStatusFlow(connection);
  const updateAdgroupStatus = new UpdateAdgroupStatusFlow(connection);
  const updateAdStatus = new UpdateAdStatusFlow(connection);
  const listAdgroups = new ListAdgroupsFlow(connection);
  const listAds = new ListAdsFlow(connection);
  const registry = new Registry([createAd, updateAd, createAdgroup, updateAdgroup, createCampaign, updateCampaign, updateCampaignStatus, updateAdgroupStatus, updateAdStatus, listAdgroups, listAds]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-tiktok-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, createAd, CreateAdInputSchema.parse, cases.get('createAd')!);
    await verifyFlow(client, updateAd, UpdateAdInputSchema.parse, cases.get('updateAd')!);
    await verifyFlow(client, createAdgroup, CreateAdgroupInputSchema.parse, cases.get('createAdgroup')!);
    await verifyFlow(client, updateAdgroup, UpdateAdgroupInputSchema.parse, cases.get('updateAdgroup')!);
    await verifyFlow(client, createCampaign, CreateCampaignInputSchema.parse, cases.get('createCampaign')!);
    await verifyFlow(client, updateCampaign, UpdateCampaignInputSchema.parse, cases.get('updateCampaign')!);
    await verifyFlow(client, updateCampaignStatus, UpdateCampaignStatusInputSchema.parse, cases.get('updateCampaignStatus')!);
    await verifyFlow(client, updateAdgroupStatus, UpdateAdgroupStatusInputSchema.parse, cases.get('updateAdgroupStatus')!);
    await verifyFlow(client, updateAdStatus, UpdateAdStatusInputSchema.parse, cases.get('updateAdStatus')!);
    await verifyFlow(client, listAdgroups, ListAdgroupsInputSchema.parse, cases.get('listAdgroups')!);
    await verifyFlow(client, listAds, ListAdsInputSchema.parse, cases.get('listAds')!);
    expect(received.sort()).toEqual([...replies.keys(), ...createTargets].sort());
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario) {
  const flowID = `tiktok-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
