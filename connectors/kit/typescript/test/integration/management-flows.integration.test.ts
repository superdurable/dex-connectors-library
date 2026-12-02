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
import { KitClient } from '../../src/client.js';
import { exactIntegerJSONCodec, parseExactIntegerJSON, newConnection, AddSubscriberToFormInputSchema, AddSubscriberToSequenceInputSchema, CreateCustomFieldInputSchema, CreateTagInputSchema, CustomFieldIDInputSchema, GetSubscriberInputSchema, ListCustomFieldsInputSchema, ListFormSubscribersInputSchema, ListFormsInputSchema, ListSequenceSubscribersInputSchema, ListSequencesInputSchema, ListTagSubscribersInputSchema, ListTagsInputSchema, TagSubscriberInputSchema, UpdateCustomFieldInputSchema, UpsertSubscriberInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/subscriber-inspection/flow.js';
import { GetSubscriberFlow, UpsertSubscriberFlow, ListTagsFlow, CreateTagFlow, TagSubscriberFlow, RemoveTagFromSubscriberFlow, ListCustomFieldsFlow, CreateCustomFieldFlow, UpdateCustomFieldFlow, DeleteCustomFieldFlow, ListFormsFlow, ListFormSubscribersFlow, AddSubscriberToFormFlow, ListSequencesFlow, ListSequenceSubscribersFlow, AddSubscriberToSequenceFlow, ListTagSubscribersFlow } from '../../examples/subscriber-inspection/operations.js';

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

it('runs Kit Flows, retries sequence enrollment, and retains large subscriber IDs', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/kit/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'getSubscriber-maximum-signed-identifier',
    'upsertSubscriber-success',
    'listTags-success',
    'createTag-success',
    'tagSubscriber-success',
    'removeTagFromSubscriber-success',
    'listCustomFields-success',
    'createCustomField-success',
    'updateCustomField-success',
    'deleteCustomField-success',
    'listForms-success',
    'listFormSubscribers-success',
    'addSubscriberToForm-success',
    'listSequences-success',
    'listSequenceSubscribers-success',
    'addSubscriberToSequence-retry-503-then-enrolled',
    'listTagSubscribers-success',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const pending: ResourceScenario['exchanges'] = [];
  const provider = new KitClient({ baseUrl: 'http://127.0.0.1:12345/v4' }, {
    resolve: async () => ({ apiKey: new SecretString('test-token') }),
  }, {
    send: async request => {
      const response = pending.shift();
      if (!response) throw new TypeError('no Kit fixture for this request');
      const url = new URL(request.url);
      expect(request.method).toBe(response.method);
      expect(decodeURIComponent(url.pathname)).toBe('/v4' + response.path);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body = request.body ? parseExactIntegerJSON(Buffer.from(request.body).toString()) : undefined;
      expect(body).toEqual(response.requestBody);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      expect(headers.get('idempotency-key')).toBeUndefined();
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'kit', name: ConnectionName });
  const getSubscriber = new GetSubscriberFlow(connection);
  const upsertSubscriber = new UpsertSubscriberFlow(connection);
  const listTags = new ListTagsFlow(connection);
  const createTag = new CreateTagFlow(connection);
  const tagSubscriber = new TagSubscriberFlow(connection);
  const removeTagFromSubscriber = new RemoveTagFromSubscriberFlow(connection);
  const listCustomFields = new ListCustomFieldsFlow(connection);
  const createCustomField = new CreateCustomFieldFlow(connection);
  const updateCustomField = new UpdateCustomFieldFlow(connection);
  const deleteCustomField = new DeleteCustomFieldFlow(connection);
  const listForms = new ListFormsFlow(connection);
  const listFormSubscribers = new ListFormSubscribersFlow(connection);
  const addSubscriberToForm = new AddSubscriberToFormFlow(connection);
  const listSequences = new ListSequencesFlow(connection);
  const listSequenceSubscribers = new ListSequenceSubscribersFlow(connection);
  const addSubscriberToSequence = new AddSubscriberToSequenceFlow(connection);
  const listTagSubscribers = new ListTagSubscribersFlow(connection);
  const registry = new Registry([
    getSubscriber,
    upsertSubscriber,
    listTags,
    createTag,
    tagSubscriber,
    removeTagFromSubscriber,
    listCustomFields,
    createCustomField,
    updateCustomField,
    deleteCustomField,
    listForms,
    listFormSubscribers,
    addSubscriberToForm,
    listSequences,
    listSequenceSubscribers,
    addSubscriberToSequence,
    listTagSubscribers
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-kit-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, getSubscriber, GetSubscriberInputSchema.parse, cases.get('getSubscriber')!, pending);
    await verifyFlow(client, upsertSubscriber, UpsertSubscriberInputSchema.parse, cases.get('upsertSubscriber')!, pending);
    await verifyFlow(client, listTags, ListTagsInputSchema.parse, cases.get('listTags')!, pending);
    await verifyFlow(client, createTag, CreateTagInputSchema.parse, cases.get('createTag')!, pending);
    await verifyFlow(client, tagSubscriber, TagSubscriberInputSchema.parse, cases.get('tagSubscriber')!, pending);
    await verifyFlow(client, removeTagFromSubscriber, TagSubscriberInputSchema.parse, cases.get('removeTagFromSubscriber')!, pending);
    await verifyFlow(client, listCustomFields, ListCustomFieldsInputSchema.parse, cases.get('listCustomFields')!, pending);
    await verifyFlow(client, createCustomField, CreateCustomFieldInputSchema.parse, cases.get('createCustomField')!, pending);
    await verifyFlow(client, updateCustomField, UpdateCustomFieldInputSchema.parse, cases.get('updateCustomField')!, pending);
    await verifyFlow(client, deleteCustomField, CustomFieldIDInputSchema.parse, cases.get('deleteCustomField')!, pending);
    await verifyFlow(client, listForms, ListFormsInputSchema.parse, cases.get('listForms')!, pending);
    await verifyFlow(client, listFormSubscribers, ListFormSubscribersInputSchema.parse, cases.get('listFormSubscribers')!, pending);
    await verifyFlow(client, addSubscriberToForm, AddSubscriberToFormInputSchema.parse, cases.get('addSubscriberToForm')!, pending);
    await verifyFlow(client, listSequences, ListSequencesInputSchema.parse, cases.get('listSequences')!, pending);
    await verifyFlow(client, listSequenceSubscribers, ListSequenceSubscribersInputSchema.parse, cases.get('listSequenceSubscribers')!, pending);
    await verifyFlow(client, addSubscriberToSequence, AddSubscriberToSequenceInputSchema.parse, cases.get('addSubscriberToSequence')!, pending);
    await verifyFlow(client, listTagSubscribers, ListTagSubscribersInputSchema.parse, cases.get('listTagSubscribers')!, pending);
    const uncertain = scenarios.find(scenario => scenario.name === 'addSubscriberToSequence-uncertain')!;
    pending.push(...uncertain.exchanges);
    const flowID = `kit-enrollment-cap-${randomUUID()}`;
    await client.startFlow(addSubscriberToSequence, flowID, AddSubscriberToSequenceInputSchema.parse(uncertain.input));
    const outcome = await client.waitForFlow(flowID, 30_000);
    expect(outcome.status).toBe('failed');
    expect(outcome.errorMessage).toMatch(/uncertain/i);
    expect(pending).toHaveLength(0);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario,
  pending: ResourceScenario['exchanges']) {
  pending.push(...scenario.exchanges);
  const flowID = `kit-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput(exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
  expect(pending).toHaveLength(0);
}
