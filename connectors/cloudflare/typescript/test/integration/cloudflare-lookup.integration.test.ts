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
import { CloudflareClient } from '../../src/client.js';
import { newConnection, type ZonesPage, CreateDNSRecordInputSchema, PurgeEntireCacheInputSchema, ListDNSRecordsInputSchema, GetDNSRecordInputSchema, UpdateDNSRecordInputSchema, DeleteDNSRecordInputSchema } from '../../src/index.js';
import { CloudflareLookupFlow, ConnectionName } from '../../examples/cloudflare-lookup/flow/workflow.js';
import {
  CreateDNSRecordFlow,
  PurgeEntireCacheFlow,
  ListDNSRecordsFlow,
  GetDNSRecordFlow,
  UpdateDNSRecordFlow,
  DeleteDNSRecordFlow,
} from '../../examples/cloudflare-lookup/operations.js';

it('lists zones through a real Dex Worker and fails an unwired rejection', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const requests: string[] = [];
  let shouldReject = false;
  const server = createServer((request, response) => {
    requests.push(`${request.method} ${request.url}`);
    if (request.method !== 'GET' || request.url !== '/zones') { response.writeHead(404).end(); return; }
    if (request.headers.authorization !== 'Bearer test-apitoken') { response.writeHead(401).end(); return; }
    response.writeHead(shouldReject ? 403 : 200, { 'Content-Type': 'application/json' });
    response.end(shouldReject ? '{"success":false}' : '{"success":true,"result":[{"id":"zone-meridian","name":"meridian.example","status":"active"}]}');
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Cloudflare fixture has no TCP address');
  const providerPort = address.port;
  const directory = await mkdtemp(join(tmpdir(), 'dex-cloudflare-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new CloudflareClient({ baseUrl: `http://127.0.0.1:${providerPort}` }, {
    resolve: async () => ({ apiToken: new SecretString('test-apitoken') }),
  });
  const flow = new CloudflareLookupFlow(newConnection(provider, { provider: 'cloudflare', name: ConnectionName }));
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const successId = `cloudflare-list-${randomUUID()}`;
    await client.startFlow(flow, successId, {});
    const success = await client.waitForFlow(successId, 60_000);
    expect(success.status, success.errorMessage).toBe('completed');
    expect(success.singleOutput<ZonesPage>().result?.[0]?.id).toBe('zone-meridian');
    shouldReject = true;
    const rejectionId = `cloudflare-rejected-${randomUUID()}`;
    await client.startFlow(flow, rejectionId, {});
    const rejection = await client.waitForFlow(rejectionId, 60_000);
    expect(rejection.status).toBe('failed');
    expect(rejection.errorMessage).toContain('providerRejected');
    expect(requests).toEqual(['GET /zones', 'GET /zones']);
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

it('runs all Cloudflare operation Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../conformance/connectors/cloudflare/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const operations: Record<string, string> = {'createDNSRecord': 'created', 'purgeEntireCache': 'purged', 'listDNSRecords': 'listed', 'getDNSRecord': 'found', 'updateDNSRecord': 'updated', 'deleteDNSRecord': 'deleted'};
  const cases = new Map(scenarios.filter(scenario =>
    scenario.name === scenario.operation + '-' + operations[scenario.operation],
  ).map(scenario => [
    'Cloudflare' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  let createRequests = 0;
  const provider = new CloudflareClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ apiToken: new SecretString('synthetic-api-key') }),
  }, {
    send: async request => {
      expect(request.headers?.Authorization).toBe('Bearer synthetic-api-key');
      const url = new URL(request.url);
      const body = request.body ? JSON.parse(Buffer.from(request.body).toString()) as unknown : undefined;
      const response = replies.get(`${request.method} ${url.pathname}`);
      if (!response) throw new Error('no Go fixture for ' + url.pathname);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      expect(body).toEqual(response.requestBody);
      expect(request.headers?.['Content-Type']).toBe(body ? 'application/json' : undefined);
      if (request.method === 'POST' && url.pathname.endsWith('/dns_records') && ++createRequests === 1)
        return { status: 503, headers: {}, body: new Uint8Array() };
      return { status: response.status, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'cloudflare', name: ConnectionName });
  const createDNSRecord = new CreateDNSRecordFlow(connection);
  const purgeEntireCache = new PurgeEntireCacheFlow(connection);
  const listDNSRecords = new ListDNSRecordsFlow(connection);
  const getDNSRecord = new GetDNSRecordFlow(connection);
  const updateDNSRecord = new UpdateDNSRecordFlow(connection);
  const deleteDNSRecord = new DeleteDNSRecordFlow(connection);
  const registry = new Registry([
    createDNSRecord,
    purgeEntireCache,
    listDNSRecords,
    getDNSRecord,
    updateDNSRecord,
    deleteDNSRecord,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-cloudflare-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, createDNSRecord, CreateDNSRecordInputSchema.parse, cases);
    await verifyResourceFlow(client, purgeEntireCache, PurgeEntireCacheInputSchema.parse, cases);
    await verifyResourceFlow(client, listDNSRecords, ListDNSRecordsInputSchema.parse, cases);
    await verifyResourceFlow(client, getDNSRecord, GetDNSRecordInputSchema.parse, cases);
    await verifyResourceFlow(client, updateDNSRecord, UpdateDNSRecordInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteDNSRecord, DeleteDNSRecordInputSchema.parse, cases);
    expect(createRequests).toBe(2);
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
  const flowId = 'cloudflare-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
