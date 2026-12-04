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
import { InsightlyClient } from '../../src/client.js';
import { newConnection, type ContactsPage, CreateRecordInputSchema, DeleteRecordInputSchema, GetRecordInputSchema, ListRecordsInputSchema, SearchRecordsInputSchema, UpdateRecordInputSchema } from '../../src/index.js';
import { ConnectionName, ContactDiscoveryFlow } from '../../examples/contact-discovery/flow.js';
import {
  ListRecordsFlow,
  GetRecordFlow,
  SearchRecordsFlow,
  CreateRecordFlow,
  UpdateRecordFlow,
  DeleteRecordFlow,
} from '../../examples/contact-discovery/operations.js';

it('retries a provider 503 and persists contacts through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Basic c3ludGhldGljLWFwaS1rZXk6') { response.writeHead(401).end(); return; }
    if (request.url !== '/v3.1/Contacts?skip=0&top=20') { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify([{ CONTACT_ID: 45678, FIRST_NAME: 'Ada', LAST_NAME: 'Lovelace', EMAIL_ADDRESS: 'ada@example.com' }]));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Insightly fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-insightly-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new InsightlyClient({ baseUrl: `http://127.0.0.1:${address.port}/v3.1` }, {
    resolve: async () => ({ apiKey: new SecretString('synthetic-api-key') }),
  });
  const connection = newConnection(provider, { provider: 'insightly', name: ConnectionName });
  const flow = new ContactDiscoveryFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `insightly-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { top: 20, skip: 0 });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<ContactsPage>().contacts?.[0]?.id).toBe(45678);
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

it('runs all Insightly record Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../conformance/connectors/insightly/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const operations = new Set(['listRecords', 'getRecord', 'searchRecords', 'createRecord', 'updateRecord', 'deleteRecord']);
  const cases = new Map(scenarios.filter(scenario =>
    operations.has(scenario.operation) && scenario.name === scenario.operation + '-success',
  ).map(scenario => [
    'Insightly' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => [scenario.exchanges[0]!.method + ' ' + scenario.exchanges[0]!.path, scenario.exchanges[0]!]));
  let createSends = 0;
  let recordReads = 0;
  const provider = new InsightlyClient({ baseUrl: 'http://127.0.0.1:12345/v3.1' }, {
    resolve: async () => ({ apiKey: new SecretString('synthetic-api-key') }),
  }, {
    send: async request => {
      expect(request.headers?.Authorization).toBe('Basic c3ludGhldGljLWFwaS1rZXk6');
      const url = new URL(request.url);
      const path = url.pathname.replace(/^\/v3\.1/, '');
      const response = replies.get(request.method + ' ' + path);
      if (!response) throw new Error('no Go fixture for ' + path);
      expect(Object.fromEntries(url.searchParams)).toEqual(Object.fromEntries(
        Object.entries(response.query ?? {}).map(([name, values]) => [name, values[0]]),
      ));
      if (request.method === 'POST' || request.method === 'PUT') {
        expect(request.headers?.['Content-Type']).toBe('application/json');
        expect(JSON.parse(Buffer.from(request.body ?? []).toString())).toEqual(response.requestBody);
      }
      if (request.method === 'POST' && ++createSends === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      if (request.method === 'GET' && path === cases.get('InsightlyGetRecordTypeScript')?.exchanges[0]?.path &&
        ++recordReads === 1) {
        const reflected = { ...JSON.parse(response.body) as object, CUSTOMFIELDS: ['synthetic-api-key'] };
        return { status: 200, headers: {}, body: Buffer.from(JSON.stringify(reflected)) };
      }
      return { status: response.status, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'insightly', name: ConnectionName });
  const listRecords = new ListRecordsFlow(connection);
  const getRecord = new GetRecordFlow(connection);
  const searchRecords = new SearchRecordsFlow(connection);
  const createRecord = new CreateRecordFlow(connection);
  const updateRecord = new UpdateRecordFlow(connection);
  const deleteRecord = new DeleteRecordFlow(connection);
  const registry = new Registry([
    listRecords,
    getRecord,
    searchRecords,
    createRecord,
    updateRecord,
    deleteRecord,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-insightly-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, listRecords, ListRecordsInputSchema.parse, cases);
    await verifyResourceFlow(client, getRecord, GetRecordInputSchema.parse, cases);
    await verifyResourceFlow(client, searchRecords, SearchRecordsInputSchema.parse, cases);
    await verifyResourceFlow(client, createRecord, CreateRecordInputSchema.parse, cases);
    await verifyResourceFlow(client, updateRecord, UpdateRecordInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteRecord, DeleteRecordInputSchema.parse, cases);
    expect(createSends).toBe(2);
    expect(recordReads).toBe(2);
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
  const flowId = 'insightly-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
