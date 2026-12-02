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
import { AdsClient } from '../../src/client.js';
import { newConnection, type AdAccountsPage, ListCampaignGroupsInputSchema, ListCampaignsInputSchema, ListCreativesInputSchema, GetAdAccountInputSchema, GetCampaignGroupInputSchema, GetCampaignInputSchema, GetCreativeInputSchema } from '../../src/index.js';
import { ConnectionName, AccountsFlow } from '../../examples/accounts/flow.js';
import {
  ListCampaignGroupsFlow,
  ListCampaignsFlow,
  ListCreativesFlow,
  GetAdAccountFlow,
  GetCampaignGroupFlow,
  GetCampaignFlow,
  GetCreativeFlow,
} from '../../examples/accounts/operations.js';

it('retries a provider 503 and persists accounts through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Bearer synthetic-linkedin-ads-token') { response.writeHead(401).end(); return; }
    const requestURL = new URL(request.url ?? '', 'http://127.0.0.1');
    if (requestURL.pathname !== '/rest/adAccounts' || requestURL.searchParams.get('q') !== 'search' || requestURL.searchParams.get('pageSize') !== '2' || request.headers['linkedin-version'] !== '202609') { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({ elements: [{ id: 507404993, name: 'Example Account' }], metadata: {} }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Accounts fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-linkedin-ads-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new AdsClient({ baseUrl: `http://127.0.0.1:${address.port}` }, {
    resolve: async () => ({ oauthClientId: 'synthetic-client', oauthClientSecret: new SecretString('synthetic-secret'), accessToken: new SecretString('synthetic-linkedin-ads-token'), refreshToken: new SecretString('synthetic-refresh') }),
  });
  const connection = newConnection(provider, { provider: 'linkedin-ads', name: ConnectionName });
  const flow = new AccountsFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `linkedin-ads-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { pageSize: 2 });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<AdAccountsPage>().accounts?.[0]?.id).toBe('507404993');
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
    requestHeaders: Record<string, string[]>;
  }[];
  expected: { output: unknown };
}

it('runs all new Ads resource Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../../conformance/connectors/linkedin/ads/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const cases = new Map(scenarios.filter(scenario =>
    [scenario.operation + '-found', scenario.operation + '-listed'].includes(scenario.name),
  ).map(scenario => [
    'LinkedInAds' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => [scenario.exchanges[0]!.path, scenario.exchanges[0]!]));
  let finderAttempts = 0;
  const provider = new AdsClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({
      oauthClientId: 'synthetic-client',
      oauthClientSecret: new SecretString('synthetic-secret'),
      accessToken: new SecretString('synthetic-linkedin-ads-token'),
      refreshToken: new SecretString('synthetic-refresh'),
    }),
  }, {
    send: async request => {
      expect(request.headers?.Authorization).toBe('Bearer synthetic-linkedin-ads-token');
      const url = new URL(request.url);
      const response = replies.get(url.pathname);
      if (!response) throw new Error('no Go fixture for ' + url.pathname);
      expect(Object.fromEntries(url.searchParams)).toEqual(Object.fromEntries(
        Object.entries(response.query ?? {}).map(([name, values]) => [name, values[0]]),
      ));
      const finder = response.requestHeaders['X-Restli-Method']?.[0];
      expect(request.headers?.['X-RestLi-Method']).toBe(finder);
      if (finder && ++finderAttempts === 1) return { status: 503, headers: {}, body: new Uint8Array() };
      return { status: 200, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'linkedin-ads', name: ConnectionName });
  const listCampaignGroups = new ListCampaignGroupsFlow(connection);
  const listCampaigns = new ListCampaignsFlow(connection);
  const listCreatives = new ListCreativesFlow(connection);
  const getAdAccount = new GetAdAccountFlow(connection);
  const getCampaignGroup = new GetCampaignGroupFlow(connection);
  const getCampaign = new GetCampaignFlow(connection);
  const getCreative = new GetCreativeFlow(connection);
  const registry = new Registry([
    listCampaignGroups,
    listCampaigns,
    listCreatives,
    getAdAccount,
    getCampaignGroup,
    getCampaign,
    getCreative,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-linkedin-ads-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, listCampaignGroups, ListCampaignGroupsInputSchema.parse, cases);
    await verifyResourceFlow(client, listCampaigns, ListCampaignsInputSchema.parse, cases);
    await verifyResourceFlow(client, listCreatives, ListCreativesInputSchema.parse, cases);
    await verifyResourceFlow(client, getAdAccount, GetAdAccountInputSchema.parse, cases);
    await verifyResourceFlow(client, getCampaignGroup, GetCampaignGroupInputSchema.parse, cases);
    await verifyResourceFlow(client, getCampaign, GetCampaignInputSchema.parse, cases);
    await verifyResourceFlow(client, getCreative, GetCreativeInputSchema.parse, cases);
    expect(finderAttempts).toBe(2);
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
  const flowId = 'linkedin-ads-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
