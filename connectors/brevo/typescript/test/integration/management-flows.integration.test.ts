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
import { BrevoClient } from '../../src/client.js';
import { exactIntegerJSONCodec, parseExactIntegerJSON, newConnection, CreateAttributeInputSchema, CreateContactInputSchema, CreateSenderInputSchema, DeleteAttributeInputSchema, DeleteContactInputSchema, DeleteSenderInputSchema, ListAttributesInputSchema, ListContactsInputSchema, ListSendersInputSchema, SendEmailInputSchema, SendTemplateEmailInputSchema, UpdateAttributeInputSchema, UpdateContactInputSchema, UpdateSenderInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/contact-sync/flow/workflow.js';
import { CreateContactFlow, ListContactsFlow, UpdateContactFlow, DeleteContactFlow, ListAttributesFlow, CreateAttributeFlow, UpdateAttributeFlow, DeleteAttributeFlow, ListSendersFlow, CreateSenderFlow, UpdateSenderFlow, DeleteSenderFlow, SendEmailFlow, SendTemplateEmailFlow } from '../../examples/contact-sync/operations.js';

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

it('runs Brevo Flows with a retry after an ambiguous email send', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/brevo/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'createContact-success',
    'listContacts-exact-integer-pagination',
    'updateContact-success',
    'deleteContact-success',
    'listAttributes-success',
    'createAttribute-category',
    'updateAttribute-category',
    'deleteAttribute-success',
    'listSenders-success',
    'createSender-success',
    'updateSender-success',
    'deleteSender-success',
    'sendEmail-unknown-resend-success',
    'sendTemplateEmail-exact-template-id',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const pending: ResourceScenario['exchanges'] = [];
  const provider = new BrevoClient({ baseUrl: 'http://127.0.0.1:12345/v3' }, {
    resolve: async () => ({ apiKey: new SecretString('brevo-test-key') }),
  }, {
    send: async request => {
      const response = pending.shift();
      if (!response) throw new TypeError('no Brevo fixture for this request');
      const url = new URL(request.url);
      expect(request.method).toBe(response.method);
      expect(decodeURIComponent(url.pathname)).toBe(response.path);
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
  const connection = newConnection(provider, { provider: 'brevo', name: ConnectionName });
  const createContact = new CreateContactFlow(connection);
  const listContacts = new ListContactsFlow(connection);
  const updateContact = new UpdateContactFlow(connection);
  const deleteContact = new DeleteContactFlow(connection);
  const listAttributes = new ListAttributesFlow(connection);
  const createAttribute = new CreateAttributeFlow(connection);
  const updateAttribute = new UpdateAttributeFlow(connection);
  const deleteAttribute = new DeleteAttributeFlow(connection);
  const listSenders = new ListSendersFlow(connection);
  const createSender = new CreateSenderFlow(connection);
  const updateSender = new UpdateSenderFlow(connection);
  const deleteSender = new DeleteSenderFlow(connection);
  const sendEmail = new SendEmailFlow(connection);
  const sendTemplateEmail = new SendTemplateEmailFlow(connection);
  const registry = new Registry([
    createContact,
    listContacts,
    updateContact,
    deleteContact,
    listAttributes,
    createAttribute,
    updateAttribute,
    deleteAttribute,
    listSenders,
    createSender,
    updateSender,
    deleteSender,
    sendEmail,
    sendTemplateEmail
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-brevo-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, createContact, CreateContactInputSchema.parse, cases.get('createContact')!, pending);
    await verifyFlow(client, listContacts, ListContactsInputSchema.parse, cases.get('listContacts')!, pending);
    await verifyFlow(client, updateContact, UpdateContactInputSchema.parse, cases.get('updateContact')!, pending);
    await verifyFlow(client, deleteContact, DeleteContactInputSchema.parse, cases.get('deleteContact')!, pending);
    await verifyFlow(client, listAttributes, ListAttributesInputSchema.parse, cases.get('listAttributes')!, pending);
    await verifyFlow(client, createAttribute, CreateAttributeInputSchema.parse, cases.get('createAttribute')!, pending);
    await verifyFlow(client, updateAttribute, UpdateAttributeInputSchema.parse, cases.get('updateAttribute')!, pending);
    await verifyFlow(client, deleteAttribute, DeleteAttributeInputSchema.parse, cases.get('deleteAttribute')!, pending);
    await verifyFlow(client, listSenders, ListSendersInputSchema.parse, cases.get('listSenders')!, pending);
    await verifyFlow(client, createSender, CreateSenderInputSchema.parse, cases.get('createSender')!, pending);
    await verifyFlow(client, updateSender, UpdateSenderInputSchema.parse, cases.get('updateSender')!, pending);
    await verifyFlow(client, deleteSender, DeleteSenderInputSchema.parse, cases.get('deleteSender')!, pending);
    await verifyFlow(client, sendEmail, SendEmailInputSchema.parse, cases.get('sendEmail')!, pending);
    await verifyFlow(client, sendTemplateEmail, SendTemplateEmailInputSchema.parse, cases.get('sendTemplateEmail')!, pending);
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
  const flowID = `brevo-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput(exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
  expect(pending).toHaveLength(0);
}
