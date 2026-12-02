// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { NimbleClient } from '../../src/client.js';
import {
  newConnection,
  SearchContactIDsInputSchema,
  CreateContactInputSchema,
  UpdateContactInputSchema,
  DeleteContactInputSchema,
  ListContactNotesInputSchema,
  GetContactNoteInputSchema,
  CreateContactNoteInputSchema,
  UpdateContactNoteInputSchema,
  DeleteContactNoteInputSchema,
} from '../../src/index.js';
import { ConnectionName } from '../../examples/contact-id-discovery/flow.js';
import {
  SearchContactIDsFlow,
  CreateContactFlow,
  UpdateContactFlow,
  DeleteContactFlow,
  ListContactNotesFlow,
  GetContactNoteFlow,
  CreateContactNoteFlow,
  UpdateContactNoteFlow,
  DeleteContactNoteFlow,
} from '../../examples/contact-id-discovery/operations.js';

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

it('runs Nimble resource Flows through a Dex Worker and retries a create', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/nimble/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'searchContactIDs-success',
    'createContact-success',
    'updateContact-success',
    'deleteContact-success',
    'listContactNotes-success',
    'getContactNote-success',
    'createContactNote-success',
    'updateContactNote-success',
    'deleteContactNote-success',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  const createTarget = 'POST /contact';
  const received: string[] = [];
  const provider = new NimbleClient({ baseUrl: 'http://127.0.0.1:12345/api/v1' }, {
    resolve: async () => ({ apiKey: new SecretString('test-token') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${decodeURIComponent(url.pathname).replace(/^\/api\/v1/, '')}`;
      const response = replies.get(target);
      if (!response) throw new Error('no Nimble fixture for ' + url.pathname);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body: unknown = request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined;
      expect(body).toEqual(response.requestBody);
      received.push(target);
      if (target === createTarget && received.filter(item => item === target).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'nimble', name: ConnectionName });
  const searchContactIDs = new SearchContactIDsFlow(connection);
  const createContact = new CreateContactFlow(connection);
  const updateContact = new UpdateContactFlow(connection);
  const deleteContact = new DeleteContactFlow(connection);
  const listContactNotes = new ListContactNotesFlow(connection);
  const getContactNote = new GetContactNoteFlow(connection);
  const createContactNote = new CreateContactNoteFlow(connection);
  const updateContactNote = new UpdateContactNoteFlow(connection);
  const deleteContactNote = new DeleteContactNoteFlow(connection);
  const registry = new Registry([
    searchContactIDs,
    createContact,
    updateContact,
    deleteContact,
    listContactNotes,
    getContactNote,
    createContactNote,
    updateContactNote,
    deleteContactNote,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-nimble-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, searchContactIDs, SearchContactIDsInputSchema.parse, cases.get('searchContactIDs')!);
    await verifyFlow(client, createContact, CreateContactInputSchema.parse, cases.get('createContact')!);
    await verifyFlow(client, updateContact, UpdateContactInputSchema.parse, cases.get('updateContact')!);
    await verifyFlow(client, deleteContact, DeleteContactInputSchema.parse, cases.get('deleteContact')!);
    await verifyFlow(client, listContactNotes, ListContactNotesInputSchema.parse, cases.get('listContactNotes')!);
    await verifyFlow(client, getContactNote, GetContactNoteInputSchema.parse, cases.get('getContactNote')!);
    await verifyFlow(client, createContactNote, CreateContactNoteInputSchema.parse, cases.get('createContactNote')!);
    await verifyFlow(client, updateContactNote, UpdateContactNoteInputSchema.parse, cases.get('updateContactNote')!);
    await verifyFlow(client, deleteContactNote, DeleteContactNoteInputSchema.parse, cases.get('deleteContactNote')!);
    expect(received.sort()).toEqual([...replies.keys(), createTarget].sort());
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario) {
  const flowID = `nimble-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
