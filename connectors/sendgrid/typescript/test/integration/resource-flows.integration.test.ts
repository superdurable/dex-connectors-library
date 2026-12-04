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
import { SendGridClient } from '../../src/client.js';
import { exactIntegerJSONCodec, parseExactIntegerJSON, newConnection, ContactIDInputSchema, CreateListInputSchema, ListContactsInputSchema, ListIDInputSchema, ListListsInputSchema, SearchContactsInputSchema, SendMailInputSchema, UpdateListInputSchema, UpsertContactInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/stats/flow/workflow.js';
import { GetContactFlow, SearchContactsFlow, ListContactsFlow, UpsertContactFlow, DeleteContactFlow, GetListFlow, ListListsFlow, UpdateListFlow, DeleteListFlow, CreateListFlow, SendMailFlow } from '../../examples/stats/operations.js';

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

it('runs SendGrid resource Flows through a Dex Worker and retries creation', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/sendgrid/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'getContact-found',
    'searchContacts-found',
    'listContacts-limit',
    'upsertContact-queued',
    'deleteContact-queued',
    'getList-found',
    'listLists-exact-large-count',
    'updateList-updated',
    'deleteList-deleted',
    'createList-created',
    'sendMail-accepted',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  const retryTargets = new Set(['POST /v3/marketing/lists', 'POST /v3/mail/send']);
  const received: string[] = [];
  const provider = new SendGridClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ apiKey: new SecretString('test-key-123') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${decodeURIComponent(url.pathname)}`;
      const response = replies.get(target);
      if (!response) throw new Error('no SendGrid fixture for ' + url.pathname);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body: unknown = request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined;
      expect(body).toEqual(response.requestBody);
      expect(headers.get('idempotency-key')).toBeUndefined();
      received.push(target);
      if (retryTargets.has(target) && received.filter(item => item === target).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'sendgrid', name: ConnectionName });
  const getContact = new GetContactFlow(connection);
  const searchContacts = new SearchContactsFlow(connection);
  const listContacts = new ListContactsFlow(connection);
  const upsertContact = new UpsertContactFlow(connection);
  const deleteContact = new DeleteContactFlow(connection);
  const getList = new GetListFlow(connection);
  const listLists = new ListListsFlow(connection);
  const updateList = new UpdateListFlow(connection);
  const deleteList = new DeleteListFlow(connection);
  const createList = new CreateListFlow(connection);
  const sendMail = new SendMailFlow(connection);
  const registry = new Registry([getContact, searchContacts, listContacts, upsertContact, deleteContact, getList, listLists, updateList, deleteList, createList, sendMail]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-sendgrid-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, getContact, ContactIDInputSchema.parse, cases.get('getContact')!);
    await verifyFlow(client, searchContacts, SearchContactsInputSchema.parse, cases.get('searchContacts')!);
    await verifyFlow(client, listContacts, ListContactsInputSchema.parse, cases.get('listContacts')!);
    await verifyFlow(client, upsertContact, UpsertContactInputSchema.parse, cases.get('upsertContact')!);
    await verifyFlow(client, deleteContact, ContactIDInputSchema.parse, cases.get('deleteContact')!);
    await verifyFlow(client, getList, ListIDInputSchema.parse, cases.get('getList')!);
    await verifyFlow(client, listLists, ListListsInputSchema.parse, cases.get('listLists')!);
    await verifyFlow(client, updateList, UpdateListInputSchema.parse, cases.get('updateList')!);
    await verifyFlow(client, deleteList, ListIDInputSchema.parse, cases.get('deleteList')!);
    await verifyFlow(client, createList, CreateListInputSchema.parse, cases.get('createList')!);
    await verifyFlow(client, sendMail, SendMailInputSchema.parse, cases.get('sendMail')!);
    expect(received.sort()).toEqual([...replies.keys(), ...retryTargets].sort());
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario) {
  const flowID = `sendgrid-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput(exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
}
