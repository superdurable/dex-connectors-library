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
import { FirestoreClient } from '../../src/client.js';
import { newConnection, type DocumentsPage, GetDocumentInputSchema, ListDocumentsInputSchema, ListRootCollectionsInputSchema, RunDocumentQueryInputSchema, WriteDocumentInputSchema } from '../../src/index.js';
import { ConnectionName, DocumentsFlow } from '../../examples/documents/flow.js';
import {
  GetDocumentFlow,
  ListDocumentDetailsFlow,
  CreateDocumentFlow,
  PutDocumentFlow,
  DeleteDocumentFlow,
  RunDocumentQueryFlow,
  ListRootCollectionsFlow,
} from '../../examples/documents/operations.js';

it('retries a provider 503 and persists documents through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Bearer synthetic-google-firestore-token') { response.writeHead(401).end(); return; }
    const requestURL = new URL(request.url ?? '', 'http://127.0.0.1');
    if (requestURL.pathname !== '/v1/projects/sample-project/databases/(default)/documents/events' || requestURL.searchParams.get('pageSize') !== '100') { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({ documents: [{ name: 'projects/sample-project/databases/(default)/documents/events/sample_document' }], nextPageToken: null }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Documents fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-google-firestore-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new FirestoreClient({ baseUrl: `http://127.0.0.1:${address.port}` }, {
    resolve: async () => ({ oauthClientId: 'synthetic-client', oauthClientSecret: new SecretString('synthetic-secret'), accessToken: new SecretString('synthetic-google-firestore-token'), refreshToken: new SecretString('synthetic-refresh') }),
  });
  const connection = newConnection(provider, { provider: 'google-firestore', name: ConnectionName });
  const flow = new DocumentsFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `google-firestore-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { projectId: 'sample-project', collectionId: 'events' });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<DocumentsPage>().documents?.[0]?.name).toBe('projects/sample-project/databases/(default)/documents/events/sample_document');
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

it('runs all new Firestore operation Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../../conformance/connectors/google/firestore/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const cases = new Map(scenarios.filter(scenario =>
    scenario.name === scenario.operation + '-success',
  ).map(scenario => [
    'Firestore' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => [scenario.exchanges[0]!.method + ' ' + scenario.exchanges[0]!.path, scenario.exchanges[0]!]));
  const createScenario = cases.get('FirestoreCreateDocumentTypeScript')!;
  const createPath = createScenario.exchanges[0]!.path;
  const { name: createName } = createScenario.expected.output as { name: string };
  let createSends = 0;
  let createReads = 0;
  let stored: object | undefined;
  const provider = new FirestoreClient({ baseUrl: 'http://127.0.0.1:12345' }, {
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
      if (request.method === 'GET' && url.pathname === '/v1/' + createName && stored) {
        createReads++;
        return { status: 200, headers: {}, body: Buffer.from(JSON.stringify(stored)) };
      }
      const response = replies.get(request.method + ' ' + url.pathname);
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
          const { fields } = submitted as { fields: Record<string, unknown> };
          const { dexRequestId, ...provided } = fields;
          const expected = { ...(response.requestBody as { fields: Record<string, unknown> }).fields };
          delete expected.dexRequestId;
          expect(provided).toEqual(expected);
          expect(dexRequestId).toEqual({ stringValue: expect.stringMatching(/^[a-f0-9]{32}$/) });
          stored = { name: createName, fields };
          return { status: 500, headers: {}, body: new Uint8Array() };
        }
        expect(submitted).toEqual(response.requestBody);
      }
      return { status: response.status, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'google-firestore', name: ConnectionName });
  const getDocument = new GetDocumentFlow(connection);
  const listDocumentDetails = new ListDocumentDetailsFlow(connection);
  const createDocument = new CreateDocumentFlow(connection);
  const putDocument = new PutDocumentFlow(connection);
  const deleteDocument = new DeleteDocumentFlow(connection);
  const runDocumentQuery = new RunDocumentQueryFlow(connection);
  const listRootCollections = new ListRootCollectionsFlow(connection);
  const registry = new Registry([
    getDocument,
    listDocumentDetails,
    createDocument,
    putDocument,
    deleteDocument,
    runDocumentQuery,
    listRootCollections,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-google-firestore-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, getDocument, GetDocumentInputSchema.parse, cases);
    await verifyResourceFlow(client, listDocumentDetails, ListDocumentsInputSchema.parse, cases);
    await verifyResourceFlow(client, createDocument, WriteDocumentInputSchema.parse, cases);
    await verifyResourceFlow(client, putDocument, WriteDocumentInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteDocument, GetDocumentInputSchema.parse, cases);
    await verifyResourceFlow(client, runDocumentQuery, RunDocumentQueryInputSchema.parse, cases);
    await verifyResourceFlow(client, listRootCollections, ListRootCollectionsInputSchema.parse, cases);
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
  const flowId = 'google-firestore-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
