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
import { MicrosoftAzureBlobClient } from '../../src/client.js';
import { newConnection, CreateContainerInputSchema, DeleteBlobInputSchema, DeleteContainerInputSchema, GetContainerInputSchema, ListBlobsInputSchema, ListContainersInputSchema, PutBlobInputSchema, type BlobDownload, type Credentials } from '../../src/index.js';
import { ConnectionName, BlobDownloadFlow } from '../../examples/blob-download/flow.js';
import { ListContainersFlow, GetContainerFlow, CreateContainerFlow, DeleteContainerFlow, ListBlobsFlow, PutBlobFlow, DeleteBlobFlow } from '../../examples/blob-download/operations.js';

it('retries a provider 503 and persists the blob download through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer((request, response) => {
    if (!request.headers.authorization?.startsWith('SharedKey exampleacct:')) { response.writeHead(401).end(); return; }
    if (request.method !== 'GET' || request.url !== '/docs/example.txt' || request.headers['x-ms-version'] !== '2023-11-03') { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'text/plain', ETag: '"0x1"' }).end('hello');
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Azure Blob Storage fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-azureblob-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { accountKey: new SecretString('c2VjcmV0LXRlc3Qta2V5') };
  const provider = new MicrosoftAzureBlobClient({ endpoint: `http://127.0.0.1:${address.port}`, accountName: 'exampleacct' }, {
    resolve: async () => credentials,
  });
  const connection = newConnection(provider, { provider: 'microsoft-azure-blob', name: ConnectionName });
  const flow = new BlobDownloadFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `azureblob-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { container: 'docs', blobName: 'example.txt' });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<BlobDownload>().dataBase64).toBe('aGVsbG8=');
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
    headers: Record<string, string>;
    method: string;
    status: number;
    requestBody?: unknown;
    requestHeaders: Record<string, string[]>;
  }[];
  expected: { output: unknown };
}

it('runs all AzureBlob operation Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../../conformance/connectors/microsoft/azure-blob/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames: Record<string, string> = {"listContainers": "listContainers-listed", "getContainer": "getContainer-found", "createContainer": "createContainer-created", "deleteContainer": "deleteContainer-deleted", "listBlobs": "listBlobs-listed", "putBlob": "putBlob-stored", "deleteBlob": "deleteBlob-deleted"};
  const cases = new Map(scenarios.filter(scenario =>
    scenario.name === sampleNames[scenario.operation],
  ).map(scenario => [
    'AzureBlob' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  const received: string[] = [];
  const createTarget = 'PUT /docs';
  const readBack = 'HEAD /docs';
  const createSignatures: string[] = [];
  const createCallIds: string[] = [];
  const provider = new MicrosoftAzureBlobClient({ endpoint: 'http://127.0.0.1:12345', accountName: 'exampleacct' }, {
    resolve: async () => ({ accountKey: new SecretString('c2VjcmV0LXRlc3Qta2V5') }),
  }, {
    now: () => new Date('2026-10-30T00:00:00Z'),
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${url.pathname}`;
      const response = replies.get(target);
      if (!response) throw new Error('no Go fixture for ' + url.pathname);
      const requestHeaders = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        const name = header.toLowerCase();
        if (target !== createTarget || (name !== 'authorization' && name !== 'x-ms-meta-dex_create_call_id')) {
          expect(requestHeaders.get(name)).toBe(values[0]);
        }
      }
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      expect(request.body ? Buffer.from(request.body).toString() : undefined).toEqual(response.requestBody);
      received.push(target);
      if (target === createTarget) {
        createSignatures.push(requestHeaders.get('authorization') ?? '');
        createCallIds.push(requestHeaders.get('x-ms-meta-dex_create_call_id') ?? '');
        if (createCallIds.length === 1) return { status: 500, headers: {}, body: new Uint8Array() };
        return { status: 409, headers: { 'x-ms-error-code': 'ContainerAlreadyExists' }, body: new Uint8Array() };
      }
      const headers = { ...response.headers };
      if (target === readBack && createCallIds[0]) headers['x-ms-meta-dex_create_call_id'] = createCallIds[0];
      return { status: response.status, headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'microsoft-azure-blob', name: ConnectionName });
  const listContainers = new ListContainersFlow(connection);
  const getContainer = new GetContainerFlow(connection);
  const createContainer = new CreateContainerFlow(connection);
  const deleteContainer = new DeleteContainerFlow(connection);
  const listBlobs = new ListBlobsFlow(connection);
  const putBlob = new PutBlobFlow(connection);
  const deleteBlob = new DeleteBlobFlow(connection);
  const registry = new Registry([
    listContainers,
    getContainer,
    createContainer,
    deleteContainer,
    listBlobs,
    putBlob,
    deleteBlob,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-microsoft-azure-blob-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, listContainers, ListContainersInputSchema.parse, cases);
    await verifyResourceFlow(client, getContainer, GetContainerInputSchema.parse, cases);
    await verifyResourceFlow(client, createContainer, CreateContainerInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteContainer, DeleteContainerInputSchema.parse, cases);
    await verifyResourceFlow(client, listBlobs, ListBlobsInputSchema.parse, cases);
    await verifyResourceFlow(client, putBlob, PutBlobInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteBlob, DeleteBlobInputSchema.parse, cases);
    expect(received.sort()).toEqual([...replies.keys(), createTarget, readBack].sort());
    expect(createCallIds).toHaveLength(2);
    expect(createCallIds[0]).toMatch(/^[0-9a-f-]{36}$/i);
    expect(createCallIds[0]).toBe(createCallIds[1]);
    expect(createSignatures).toHaveLength(2);
    expect(createSignatures[0]).toMatch(/^SharedKey exampleacct:/);
    expect(createSignatures[0]).toBe(createSignatures[1]);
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
  const flowId = 'microsoft-azure-blob-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
