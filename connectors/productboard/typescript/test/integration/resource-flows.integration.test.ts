// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { isDeepStrictEqual } from 'node:util';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { ProductboardClient } from '../../src/client.js';
import {
  newConnection,
  GetFeatureInputSchema,
  CreateFeatureInputSchema,
  RenameFeatureInputSchema,
  DeleteFeatureInputSchema,
  ListNotesInputSchema,
  GetNoteInputSchema,
  CreateTextNoteInputSchema,
  RenameNoteInputSchema,
  ArchiveNoteInputSchema,
  DeleteNoteInputSchema,
} from '../../src/index.js';
import { ConnectionName } from '../../examples/feature-discovery/flow.js';
import {
  GetFeatureFlow,
  CreateFeatureFlow,
  RenameFeatureFlow,
  DeleteFeatureFlow,
  ListNotesFlow,
  GetNoteFlow,
  CreateTextNoteFlow,
  RenameNoteFlow,
  ArchiveNoteFlow,
  DeleteNoteFlow,
} from '../../examples/feature-discovery/operations.js';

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

it('runs Productboard resource Flows through a Dex Worker and retries a create', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/productboard/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'getFeature-found',
    'createFeature-created',
    'renameFeature-renamed',
    'deleteFeature-deleted',
    'listNotes-listed',
    'getNote-found',
    'createTextNote-created',
    'renameNote-renamed',
    'archiveNote-archived',
    'deleteNote-deleted',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const replies = [...cases.values()].map(scenario => ({
    operation: scenario.operation, exchange: scenario.exchanges[0]!,
  }));
  const received: string[] = [];
  const provider = new ProductboardClient({ baseUrl: 'http://127.0.0.1:12345/v2' }, {
    resolve: async () => ({ apiToken: new SecretString('sample-productboard-token') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const path = decodeURIComponent(url.pathname).replace(/^\/v2/, '');
      const body: unknown = request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined;
      const reply = replies.find(({ exchange }) => exchange.method === request.method &&
        exchange.path === path && isDeepStrictEqual(exchange.requestBody, body));
      if (!reply) throw new Error('no Productboard fixture for ' + url.pathname);
      const { operation, exchange: response } = reply;
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      received.push(operation);
      if (operation === 'createFeature' && received.filter(item => item === operation).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'productboard', name: ConnectionName });
  const getFeature = new GetFeatureFlow(connection);
  const createFeature = new CreateFeatureFlow(connection);
  const renameFeature = new RenameFeatureFlow(connection);
  const deleteFeature = new DeleteFeatureFlow(connection);
  const listNotes = new ListNotesFlow(connection);
  const getNote = new GetNoteFlow(connection);
  const createTextNote = new CreateTextNoteFlow(connection);
  const renameNote = new RenameNoteFlow(connection);
  const archiveNote = new ArchiveNoteFlow(connection);
  const deleteNote = new DeleteNoteFlow(connection);
  const registry = new Registry([
    getFeature,
    createFeature,
    renameFeature,
    deleteFeature,
    listNotes,
    getNote,
    createTextNote,
    renameNote,
    archiveNote,
    deleteNote,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-productboard-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, getFeature, GetFeatureInputSchema.parse, cases.get('getFeature')!);
    await verifyFlow(client, createFeature, CreateFeatureInputSchema.parse, cases.get('createFeature')!);
    await verifyFlow(client, renameFeature, RenameFeatureInputSchema.parse, cases.get('renameFeature')!);
    await verifyFlow(client, deleteFeature, DeleteFeatureInputSchema.parse, cases.get('deleteFeature')!);
    await verifyFlow(client, listNotes, ListNotesInputSchema.parse, cases.get('listNotes')!);
    await verifyFlow(client, getNote, GetNoteInputSchema.parse, cases.get('getNote')!);
    await verifyFlow(client, createTextNote, CreateTextNoteInputSchema.parse, cases.get('createTextNote')!);
    await verifyFlow(client, renameNote, RenameNoteInputSchema.parse, cases.get('renameNote')!);
    await verifyFlow(client, archiveNote, ArchiveNoteInputSchema.parse, cases.get('archiveNote')!);
    await verifyFlow(client, deleteNote, DeleteNoteInputSchema.parse, cases.get('deleteNote')!);
    expect(received.sort()).toEqual([...cases.keys(), 'createFeature'].sort());
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario) {
  const flowID = `productboard-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
