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
import { TagManagerClient } from '../../src/client.js';
import { ListChildResourcesInputSchema, ResourcePathInputSchema, newConnection, type AccountsPage } from '../../src/index.js';
import { ConnectionName, AccountsFlow } from '../../examples/accounts/flow.js';
import { resourceFlows } from '../../examples/accounts/resource-flows.js';

it('retries a provider 503 and persists accounts through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Bearer synthetic-google-tag-manager-token') { response.writeHead(401).end(); return; }
    if (request.url !== '/tagmanager/v2/accounts') { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({ account: [{ path: 'accounts/123456', name: 'Example Account' }] }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Tag Manager fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-google-tag-manager-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new TagManagerClient({ baseUrl: `http://127.0.0.1:${address.port}` }, {
    resolve: async () => ({ oauthClientId: 'synthetic-client', oauthClientSecret: new SecretString('synthetic-secret'), accessToken: new SecretString('synthetic-google-tag-manager-token'), refreshToken: new SecretString('synthetic-refresh') }),
  });
  const connection = newConnection(provider, { provider: 'google-tag-manager', name: ConnectionName });
  const flow = new AccountsFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `google-tag-manager-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { pageToken: '' });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<AccountsPage>().accounts?.[0]?.path).toBe('accounts/123456');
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
  exchanges: { path: string; query?: Record<string, string[]>; body: string }[];
  expected: { branch: string; output: object };
}

it('runs resource inspection Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../../conformance/connectors/google/tag-manager/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const cases = new Map(scenarios.filter(scenario =>
    [scenario.operation + '-found', scenario.operation + '-listed'].includes(scenario.name) &&
    ['found', 'listed'].includes(scenario.expected.branch) && scenario.exchanges.length === 1,
  ).map(scenario => [
    'TagManager' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const responses = new Map([...cases.values()].map(scenario => [scenario.exchanges[0]!.path, scenario.exchanges[0]!]));
  const provider = new TagManagerClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({
      oauthClientId: 'synthetic-client',
      oauthClientSecret: new SecretString('synthetic-secret'),
      accessToken: new SecretString('synthetic-tagmanager-token'),
      refreshToken: new SecretString('synthetic-refresh'),
    }),
  }, {
    send: async request => {
      expect(request.headers?.Authorization).toBe('Bearer synthetic-tagmanager-token');
      const url = new URL(request.url);
      const response = responses.get(url.pathname);
      if (!response) throw new Error('no Go fixture for ' + url.pathname);
      expect(Object.fromEntries(url.searchParams)).toEqual(Object.fromEntries(
        Object.entries(response.query ?? {}).map(([name, values]) => [name, values[0]]),
      ));
      return { status: 200, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const { resources, pages } = resourceFlows(newConnection(provider, {
    provider: 'google-tag-manager', name: ConnectionName,
  }));
  const registry = new Registry([...resources, ...pages]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-google-tag-manager-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    for (const flow of resources) {
      const scenario = findResourceScenario(cases, flow.getFlowType());
      await verifyResourceFlow(client, flow, ResourcePathInputSchema.parse(scenario.input), scenario.expected.output);
    }
    for (const flow of pages) {
      const scenario = findResourceScenario(cases, flow.getFlowType());
      await verifyResourceFlow(client, flow, ListChildResourcesInputSchema.parse(scenario.input), scenario.expected.output);
    }
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);


function findResourceScenario(cases: Map<string, ResourceScenario>, flowType: string): ResourceScenario {
  const scenario = cases.get(flowType);
  if (!scenario) throw new Error('no Go fixture for ' + flowType);
  return scenario;
}

async function verifyResourceFlow<Input>(client: Client, flow: Flow<Input>, input: Input, expected: object): Promise<void> {
  const flowId = 'gtm-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, input);
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(expected);
}
