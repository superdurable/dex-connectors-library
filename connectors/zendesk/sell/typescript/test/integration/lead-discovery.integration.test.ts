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
import { ZendeskSellClient } from '../../src/client.js';
import { newConnection, CreateLeadInputSchema, CreateRecordInputSchema, DeleteLeadInputSchema, DeleteRecordInputSchema, GetRecordInputSchema, ListRecordsInputSchema, UpdateLeadInputSchema, UpdateRecordInputSchema, type LeadsPage } from '../../src/index.js';
import { ConnectionName, LeadDiscoveryFlow } from '../../examples/lead-discovery/flow.js';
import { ListRecordsFlow, GetRecordFlow, CreateRecordFlow, UpdateRecordFlow, DeleteRecordFlow, CreateLeadFlow, UpdateLeadFlow, DeleteLeadFlow } from '../../examples/lead-discovery/operations.js';

it('retries a provider 503 and persists leads through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Bearer synthetic-api-key') { response.writeHead(401).end(); return; }
    if (request.url !== '/v2/leads?page=1&per_page=20') { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({ items: [{ data: { id: 144, first_name: 'Ada', last_name: 'Lovelace', email: 'ada@example.com', organization_name: 'Example Co' } }] }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('ZendeskSell fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-zendesk-sell-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new ZendeskSellClient({ baseUrl: `http://127.0.0.1:${address.port}/v2` }, {
    resolve: async () => ({ accessToken: new SecretString('synthetic-api-key') }),
  });
  const connection = newConnection(provider, { provider: 'zendesk-sell', name: ConnectionName });
  const flow = new LeadDiscoveryFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `zendesk-sell-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { page: 1, perPage: 20 });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<LeadsPage>().leads?.[0]?.id).toBe(144);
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

it('runs all ZendeskSell operation Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../../conformance/connectors/zendesk/sell/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames: Record<string, string> = {"listRecords": "listRecords-contacts", "getRecord": "getRecord-contacts", "createRecord": "createRecord-contacts", "updateRecord": "updateRecord-contacts", "deleteRecord": "deleteRecord-contacts", "createLead": "createLead-success", "updateLead": "updateLead-success", "deleteLead": "deleteLead-success"};
  const cases = new Map(scenarios.filter(scenario =>
    scenario.name === sampleNames[scenario.operation],
  ).map(scenario => [
    'ZendeskSell' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  const received: string[] = [];
  const retryTarget = 'POST /contacts';
  const provider = new ZendeskSellClient({ baseUrl: 'http://127.0.0.1:12345/v2' }, {
    resolve: async () => ({ accessToken: new SecretString('test-token') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${url.pathname.replace(/^\/v2/, '')}`;
      const response = replies.get(target);
      if (!response) throw new Error('no Go fixture for ' + url.pathname);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) expect(headers.get(header.toLowerCase())).toBe(values[0]);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body: unknown = request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined;
      expect(body).toEqual(response.requestBody);
      received.push(target);
      if (target === retryTarget && received.filter(item => item === target).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'zendesk-sell', name: ConnectionName });
  const listRecords = new ListRecordsFlow(connection);
  const getRecord = new GetRecordFlow(connection);
  const createRecord = new CreateRecordFlow(connection);
  const updateRecord = new UpdateRecordFlow(connection);
  const deleteRecord = new DeleteRecordFlow(connection);
  const createLead = new CreateLeadFlow(connection);
  const updateLead = new UpdateLeadFlow(connection);
  const deleteLead = new DeleteLeadFlow(connection);
  const registry = new Registry([
    listRecords,
    getRecord,
    createRecord,
    updateRecord,
    deleteRecord,
    createLead,
    updateLead,
    deleteLead,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-zendesk-sell-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, listRecords, ListRecordsInputSchema.parse, cases);
    await verifyResourceFlow(client, getRecord, GetRecordInputSchema.parse, cases);
    await verifyResourceFlow(client, createRecord, CreateRecordInputSchema.parse, cases);
    await verifyResourceFlow(client, updateRecord, UpdateRecordInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteRecord, DeleteRecordInputSchema.parse, cases);
    await verifyResourceFlow(client, createLead, CreateLeadInputSchema.parse, cases);
    await verifyResourceFlow(client, updateLead, UpdateLeadInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteLead, DeleteLeadInputSchema.parse, cases);
    expect(received.sort()).toEqual([...replies.keys(), retryTarget].sort());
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
  const flowId = 'zendesk-sell-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
