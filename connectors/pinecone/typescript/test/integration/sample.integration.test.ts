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
import { PineconeClient } from '../../src/client.js';
import { newConnection, type UpsertVectorsOutput, FetchVectorsInputSchema, ListVectorIDsInputSchema, DescribeIndexStatsInputSchema, UpdateVectorInputSchema, DeleteVectorsInputSchema, ClearNamespaceInputSchema } from '../../src/index.js';
import { ConnectionName, PineconeSampleFlow } from '../../examples/sample-pinecone/flow/workflow.js';
import {
  FetchVectorsFlow,
  ListVectorIDsFlow,
  DescribeIndexStatsFlow,
  UpdateVectorFlow,
  DeleteVectorsFlow,
  ClearNamespaceFlow,
} from '../../examples/sample-pinecone/operations.js';

it('upserts and fails an unwired rejection through a real Dex Worker and Client', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const requests: string[] = [];
  const requestBodies: string[] = [];
  const server = createServer((request, response) => {
    requests.push(`${request.method} ${request.url}`);
    if (request.method !== 'POST' || request.url !== '/vectors/upsert') { response.writeHead(404).end(); return; }
    if (request.headers['api-key'] !== 'pinecone-test-key') { response.writeHead(401).end(); return; }
    const chunks: Buffer[] = [];
    request.on('data', (chunk: Buffer) => chunks.push(chunk));
    request.on('end', () => {
      const requestBody = Buffer.concat(chunks).toString('utf8');
      requestBodies.push(requestBody);
      const body = JSON.parse(requestBody) as { vectors: Array<{ id: string }> };
      if (body.vectors[0]?.id === 'reject') { response.writeHead(403, { 'Content-Type': 'application/json' }).end('{"message":"request rejected"}'); return; }
      response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({ upsertedCount: body.vectors.length }));
    });
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Pinecone fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-pinecone-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new PineconeClient({ baseUrl: `http://127.0.0.1:${address.port}` }, {
    resolve: async () => ({ apiKey: new SecretString('pinecone-test-key') }),
  });
  const flow = new PineconeSampleFlow(newConnection(provider, { provider: 'pinecone', name: ConnectionName }));
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const successId = `pinecone-upsert-${randomUUID()}`;
    await client.startFlow(flow, successId, { namespace: 'example', vectors: [{ id: 'vec-meridian', values: [0.123456789, 16777217, 0.30000001192092896] }] });
    const success = await client.waitForFlow(successId, 60_000);
    expect(success.status, success.errorMessage).toBe('completed');
    expect(success.singleOutput<UpsertVectorsOutput>().upsertedCount).toBe(1);
    expect(requestBodies[0]).toContain('"values":[0.12345679,16777216,0.3]');
    const rejectionId = `pinecone-rejected-${randomUUID()}`;
    await client.startFlow(flow, rejectionId, { vectors: [{ id: 'reject', values: [1, 2] }] });
    const rejected = await client.waitForFlow(rejectionId, 60_000);
    expect(rejected.status).toBe('failed');
    expect(rejected.errorMessage).toContain('providerRejected');
    expect(requests).toHaveLength(2);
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

it('runs all Pinecone operation Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../conformance/connectors/pinecone/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const operations = new Set(['fetchVectors', 'listVectorIDs', 'describeIndexStats', 'updateVector', 'deleteVectors', 'clearNamespace']);
  const cases = new Map(scenarios.filter(scenario =>
    operations.has(scenario.operation) && scenario.name === scenario.operation + '-success',
  ).map(scenario => [
    'Pinecone' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    const clearsNamespace = Boolean((exchange.requestBody as { deleteAll?: boolean } | undefined)?.deleteAll);
    return [`${exchange.method} ${exchange.path} ${clearsNamespace}`, exchange];
  }));
  let updates = 0;
  const provider = new PineconeClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ apiKey: new SecretString('synthetic-api-key') }),
  }, {
    send: async request => {
      expect(request.headers?.['Api-Key']).toBe('synthetic-api-key');
      expect(request.headers?.['X-Pinecone-Api-Version']).toBe('2025-04');
      const url = new URL(request.url);
      const body = request.body ? JSON.parse(Buffer.from(request.body).toString()) as { deleteAll?: boolean } : undefined;
      const response = replies.get(`${request.method} ${url.pathname} ${Boolean(body?.deleteAll)}`);
      if (!response) throw new Error('no Go fixture for ' + url.pathname);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      expect(body).toEqual(response.requestBody);
      expect(request.headers?.['Content-Type']).toBe(body ? 'application/json' : undefined);
      if (url.pathname === '/vectors/update' && ++updates === 1)
        return { status: 500, headers: {}, body: new Uint8Array() };
      return { status: response.status, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'pinecone', name: ConnectionName });
  const fetchVectors = new FetchVectorsFlow(connection);
  const listVectorIDs = new ListVectorIDsFlow(connection);
  const describeIndexStats = new DescribeIndexStatsFlow(connection);
  const updateVector = new UpdateVectorFlow(connection);
  const deleteVectors = new DeleteVectorsFlow(connection);
  const clearNamespace = new ClearNamespaceFlow(connection);
  const registry = new Registry([
    fetchVectors,
    listVectorIDs,
    describeIndexStats,
    updateVector,
    deleteVectors,
    clearNamespace,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-pinecone-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, fetchVectors, FetchVectorsInputSchema.parse, cases);
    await verifyResourceFlow(client, listVectorIDs, ListVectorIDsInputSchema.parse, cases);
    await verifyResourceFlow(client, describeIndexStats, DescribeIndexStatsInputSchema.parse, cases);
    await verifyResourceFlow(client, updateVector, UpdateVectorInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteVectors, DeleteVectorsInputSchema.parse, cases);
    await verifyResourceFlow(client, clearNamespace, ClearNamespaceInputSchema.parse, cases);
    expect(updates).toBe(2);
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
  const flowId = 'pinecone-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
