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
import { CloudStorageClient } from '../../src/client.js';
import { newConnection, type ObjectsPage, CreateBucketInputSchema, DeleteBucketInputSchema, DeleteObjectInputSchema, GetBucketInputSchema, ListBucketsInputSchema, UpdateBucketLabelsInputSchema, UpdateObjectMetadataInputSchema } from '../../src/index.js';
import { ConnectionName, ObjectsFlow } from '../../examples/objects/flow.js';
import {
  ListBucketsFlow,
  GetBucketFlow,
  CreateBucketFlow,
  UpdateBucketLabelsFlow,
  DeleteBucketFlow,
  UpdateObjectMetadataFlow,
  DeleteObjectFlow,
} from '../../examples/objects/operations.js';

it('retries a provider 503 and persists an object page through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Bearer synthetic-google-cloud-storage-token') { response.writeHead(401).end(); return; }
    const requestURL = new URL(request.url ?? '', 'http://127.0.0.1');
    if (requestURL.pathname !== '/storage/v1/b/example-bucket/o' || requestURL.searchParams.get('maxResults') !== '100') { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({ items: [{ name: 'example.txt', generation: '123' }] }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Objects fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-google-cloud-storage-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new CloudStorageClient({ baseUrl: `http://127.0.0.1:${address.port}` }, {
    resolve: async () => ({ oauthClientId: 'synthetic-client', oauthClientSecret: new SecretString('synthetic-secret'), accessToken: new SecretString('synthetic-google-cloud-storage-token'), refreshToken: new SecretString('synthetic-refresh') }),
  });
  const connection = newConnection(provider, { provider: 'google-cloud-storage', name: ConnectionName });
  const flow = new ObjectsFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `google-cloud-storage-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { bucket: 'example-bucket', prefix: '', pageSize: 0, pageToken: '' });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<ObjectsPage>().objects?.[0]?.name).toBe('example.txt');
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

it('runs all Cloud Storage resource Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../../conformance/connectors/google/cloud-storage/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const operations: Record<string, string> = {
    listBuckets: 'listed', getBucket: 'found', createBucket: 'created',
    updateBucketLabels: 'updated', deleteBucket: 'deleted',
    updateObjectMetadata: 'updated', deleteObject: 'deleted',
  };
  const cases = new Map(scenarios.filter(scenario =>
    scenario.name === scenario.operation + '-' + operations[scenario.operation],
  ).map(scenario => [
    'CloudStorage' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => [scenario.exchanges[0]!.method + ' ' + scenario.exchanges[0]!.path, scenario.exchanges[0]!]));
  const createScenario = cases.get('CloudStorageCreateBucketTypeScript')!;
  const createPath = createScenario.exchanges[0]!.path;
  const { name: createName } = createScenario.expected.output as { name: string };
  let createSends = 0;
  let createReads = 0;
  let stored: object | undefined;
  const provider = new CloudStorageClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({
      oauthClientId: 'synthetic-client',
      oauthClientSecret: new SecretString('synthetic-secret'),
      accessToken: new SecretString('synthetic-firestore-token'),
      refreshToken: new SecretString('synthetic-refresh'),
    }),
  }, {
    send: async request => {
      expect(request.headers?.Authorization).toBe('Bearer synthetic-firestore-token');
      const url = new URL(request.url);
      if (request.method === 'GET' && url.pathname === '/storage/v1/b/' + createName && stored) {
        createReads++;
        return { status: 200, headers: {}, body: Buffer.from(JSON.stringify(stored)) };
      }
      const response = replies.get(request.method + ' ' + decodeURIComponent(url.pathname));
      if (!response) throw new Error('no Go fixture for ' + url.pathname);
      expect(Object.fromEntries(url.searchParams)).toEqual(Object.fromEntries(
        Object.entries(response.query ?? {}).map(([name, values]) => [name, values[0]]),
      ));
      expect(request.method).toBe(response.method);
      if (request.method === 'POST' || request.method === 'PATCH') {
        expect(request.headers?.['Content-Type']).toBe('application/json');
        const submitted: unknown = JSON.parse(Buffer.from(request.body ?? []).toString());
        if (request.method === 'POST' && url.pathname === createPath) {
          createSends++;
          const body = submitted as { name: string; location: string; labels: { dex_request_id: string } };
          const expected = response.requestBody as { name: string; location: string };
          expect(body.name).toBe(expected.name);
          expect(body.location).toBe(expected.location);
          expect(body.labels.dex_request_id).toMatch(/^[a-f0-9]{32}$/);
          stored = { ...body, projectNumber: url.searchParams.get('project') };
          return { status: 500, headers: {}, body: new Uint8Array() };
        }
        expect(submitted).toEqual(response.requestBody);
      }
      return { status: response.status, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'google-cloud-storage', name: ConnectionName });
  const listBuckets = new ListBucketsFlow(connection);
  const getBucket = new GetBucketFlow(connection);
  const createBucket = new CreateBucketFlow(connection);
  const updateBucketLabels = new UpdateBucketLabelsFlow(connection);
  const deleteBucket = new DeleteBucketFlow(connection);
  const updateObjectMetadata = new UpdateObjectMetadataFlow(connection);
  const deleteObject = new DeleteObjectFlow(connection);
  const registry = new Registry([
    listBuckets,
    getBucket,
    createBucket,
    updateBucketLabels,
    deleteBucket,
    updateObjectMetadata,
    deleteObject,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-google-cloud-storage-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, listBuckets, ListBucketsInputSchema.parse, cases);
    await verifyResourceFlow(client, getBucket, GetBucketInputSchema.parse, cases);
    await verifyResourceFlow(client, createBucket, CreateBucketInputSchema.parse, cases);
    await verifyResourceFlow(client, updateBucketLabels, UpdateBucketLabelsInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteBucket, DeleteBucketInputSchema.parse, cases);
    await verifyResourceFlow(client, updateObjectMetadata, UpdateObjectMetadataInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteObject, DeleteObjectInputSchema.parse, cases);
    expect(createSends).toBe(1);
    expect(createReads).toBe(1);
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
  const flowId = 'google-cloud-storage-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
