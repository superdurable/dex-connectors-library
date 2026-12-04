// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, jsonCodec, stringCodec } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { ActiveCampaignClient } from '../../src/client.js';
import { newConnection, type ContactsPage } from '../../src/index.js';
import { ConnectionName, ContactInspectionFlow } from '../../examples/contact-inspection/flow.js';

import { ContactAudienceFlow } from '../../examples/contact-inspection/contact-audience.js';
import { AccountContactInspectionFlow } from '../../examples/contact-inspection/account-contact-inspection.js';
import { CommerceConnectionInspectionFlow } from '../../examples/contact-inspection/commerce-connection-inspection.js';
import { parseExactIntegerJSON } from '@superdurable/connector-activecampaign';
import { StoreOrderFlow } from '../../examples/contact-inspection/store-order.js';
import { UpsertEcommerceOrderInputSchema } from '@superdurable/connector-activecampaign';
import { ResourceCreationFlow, type CreationRequest } from '../../examples/contact-inspection/resource-creation.js';
import { ContactMembershipFlow } from '../../examples/contact-inspection/contact-membership.js';
import { ResourceUpdateFlow } from '../../examples/contact-inspection/resource-update.js';
import { ResourceDeletionFlow } from '../../examples/contact-inspection/resource-deletion.js';
import { DealInspectionFlow } from '../../examples/contact-inspection/deal-inspection.js';
import { EcommerceCustomerInspectionFlow } from '../../examples/contact-inspection/ecommerce-customer-inspection.js';
import { EcommerceOrderInspectionFlow } from '../../examples/contact-inspection/ecommerce-order-inspection.js';
import { EcommerceOrderProductInspectionFlow } from '../../examples/contact-inspection/ecommerce-order-product-inspection.js';
import { AccountInspectionFlow } from '../../examples/contact-inspection/account-inspection.js';
import { TagInspectionFlow } from '../../examples/contact-inspection/tag-inspection.js';
import { ListInspectionFlow } from '../../examples/contact-inspection/list-inspection.js';
import { DealNoteInspectionFlow } from '../../examples/contact-inspection/deal-note-inspection.js';

it('retries a provider 503 and persists the contact page through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers['api-token'] !== 'synthetic-api-key') {
      response.writeHead(401).end();
      return;
    }
    if (request.url !== '/api/3/contacts?limit=20&offset=0') {
      response.writeHead(404).end();
      return;
    }
    attempts++;
    if (attempts === 1) {
      response.writeHead(503).end();
      return;
    }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(
      JSON.stringify({
        contacts: [{ id: '68', email: 'ada@example.com', firstName: 'Ada', lastName: 'Lovelace' }],
        meta: { total: '1' },
      }),
    );
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('ActiveCampaign fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-activecampaign-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new ActiveCampaignClient(
    { baseUrl: `http://127.0.0.1:${address.port}/api/3` },
    {
      resolve: async () => ({ apiKey: new SecretString('synthetic-api-key') }),
    },
  );
  const connection = newConnection(provider, { provider: 'activecampaign', name: ConnectionName });
  const flow = new ContactInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `activecampaign-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { offset: 0, limit: 20 });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<ContactsPage>().contacts?.[0]?.id).toBe('68');
    expect(attempts).toBe(2);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}, 120_000);

interface RecordedRead {
  name: string;
  expected: { output: object };
  exchanges: { path: string; query?: Record<string, string[]>; body: string }[];
}
const recordingFile =
  process.env.CONNECTOR_CONFORMANCE_FIXTURE ??
  new URL('../../../../../conformance/connectors/activecampaign/scenarios.json', import.meta.url);
const recordings = (parseExactIntegerJSON(readFileSync(recordingFile, 'utf8')) as { scenarios: RecordedRead[] })
  .scenarios;

it.each([
  { resource: 'ContactAudience', Flow: ContactAudienceFlow },
  { resource: 'AccountContact', Flow: AccountContactInspectionFlow },
  { resource: 'Connection', Flow: CommerceConnectionInspectionFlow },
  { resource: 'Deal', Flow: DealInspectionFlow },
  { resource: 'EcommerceCustomer', Flow: EcommerceCustomerInspectionFlow },
  { resource: 'EcommerceOrder', Flow: EcommerceOrderInspectionFlow },
  { resource: 'EcommerceOrderProduct', Flow: EcommerceOrderProductInspectionFlow },
  { resource: 'OrderLines', Flow: EcommerceOrderProductInspectionFlow },
  { resource: 'Account', Flow: AccountInspectionFlow },
  { resource: 'Tag', Flow: TagInspectionFlow },
  { resource: 'List', Flow: ListInspectionFlow },
  { resource: 'DealNote', Flow: DealNoteInspectionFlow },
])(
  'retries $resource detail and completes an empty page on Dex',
  async ({ resource, Flow }) => {
    const isAudience = resource === 'ContactAudience';
    const pageScenario = recordings.find(
      (s) =>
        s.name ===
        (isAudience
          ? 'listContactListMemberships-success'
          : resource === 'OrderLines'
            ? 'listProductsForEcommerceOrder-success'
            : `list${resource}s-success`),
    )!;
    const page = pageScenario.exchanges[0]!;
    const detail = recordings.find(
      (s) =>
        s.name ===
        (isAudience
          ? 'listContactTags-success'
          : resource === 'OrderLines'
            ? 'getEcommerceOrderProduct-success'
            : `get${resource}-success`),
    )!;
    const detailExchange = detail.exchanges[0]!;
    const calls: string[] = [];
    let emptyPage = false;
    const server = createServer((request, response) => {
      const url = new URL(request.url!, 'http://localhost');
      calls.push(url.pathname);
      if (request.headers['api-token'] !== 'synthetic-api-key') {
        response.writeHead(401).end();
        return;
      }
      if (url.pathname === '/api/3' + page.path) {
        const parameters = Object.fromEntries(
          Object.keys(page.query ?? {}).map((key) => [key, url.searchParams.getAll(key)]),
        );
        if (JSON.stringify(parameters) !== JSON.stringify(page.query)) {
          response.writeHead(400).end();
          return;
        }
        const body = JSON.parse(page.body) as Record<string, unknown>;
        if (emptyPage) body[resource === 'OrderLines' ? 'ecomOrderProducts' : page.path.slice(1)] = [];
        response.writeHead(200).end(JSON.stringify(body));
      } else if (url.pathname === '/api/3' + detailExchange.path) {
        response.writeHead(calls.length === 2 ? 503 : 200).end(detailExchange.body);
      } else response.writeHead(404).end();
    });
    server.listen(0, '127.0.0.1');
    await once(server, 'listening');
    const address = server.address();
    if (!address || typeof address === 'string') throw new Error('fixture port unavailable');
    const directory = await mkdtemp(join(tmpdir(), 'dex-activecampaign-'));
    const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
    const provider = new ActiveCampaignClient(
      { baseUrl: `http://127.0.0.1:${address.port}/api/3` },
      {
        resolve: async () => ({ apiKey: new SecretString('synthetic-api-key') }),
      },
    );
    const flow = new Flow(newConnection(provider, { provider: 'activecampaign', name: ConnectionName }));
    const registry = new Registry([flow]);
    const options = { serverAddress: process.env.DEX_FLOW_SERVICE_ADDRESS! };
    const worker = new Worker(registry, cache, options);
    const client = new Client(registry, cache, options);
    try {
      await worker.start();
      await worker.waitPullRegistered({ timeoutMs: 30_000 });
      for (emptyPage of [false, true]) {
        calls.length = 0;
        const flowId = `activecampaign-${randomUUID()}`;
        if (flow instanceof EcommerceOrderProductInspectionFlow && resource === 'OrderLines')
          await client.startFlow(flow, flowId, { orderId: '1', offset: 2, limit: 3 });
        else if (flow instanceof ContactAudienceFlow)
          await client.startFlow(flow, flowId, { contactId: '68', offset: 2, limit: 3 });
        else if (flow instanceof EcommerceCustomerInspectionFlow)
          await client.startFlow(flow, flowId, {
            connectionId: '3',
            email: 'person@example.com',
            externalId: 'store-customer-1',
          });
        else if (flow instanceof EcommerceOrderInspectionFlow)
          await client.startFlow(flow, flowId, {
            connectionId: '3',
            email: 'person@example.com',
            externalId: 'store-order-1',
            limit: 3,
            offset: 2,
          });
        else if (flow instanceof DealNoteInspectionFlow)
          await client.startFlow(flow, flowId, { offset: 2, limit: 3, dealId: '46' });
        else if (flow instanceof AccountContactInspectionFlow)
          await client.startFlow(flow, flowId, { accountId: '2', contactId: '3', offset: 2, limit: 3 });
        else if (flow instanceof CommerceConnectionInspectionFlow)
          await client.startFlow(flow, flowId, { service: 'fooCommerce', externalId: 'store-1' });
        else await client.startFlow(flow, flowId, { offset: 2, limit: 3 });
        const result = await client.waitForFlow(flowId, 30_000);
        expect(result.status, result.errorMessage).toBe('completed');
        const expected = isAudience
          ? {
              memberships: emptyPage
                ? { ...pageScenario.expected.output, memberships: [] }
                : pageScenario.expected.output,
              tags: detail.expected.output,
            }
          : { record: emptyPage ? null : detail.expected.output };
        expect(result.singleOutput()).toEqual(expected);
        expect(calls).toEqual(
          emptyPage && !isAudience
            ? ['/api/3' + page.path]
            : ['/api/3' + page.path, '/api/3' + detailExchange.path, '/api/3' + detailExchange.path],
        );
      }
    } finally {
      await client.close();
      await worker.close();
      cache.close();
      await rm(directory, { recursive: true, force: true });
      await new Promise<void>((resolve) => server.close(() => resolve()));
    }
  },
  120_000,
);

it.each([
  ['account', 'accounts'],
  ['accountContact', 'accountContacts'],
  ['connection', 'connections'],
  ['deal', 'deals'],
  ['ecommerceCustomer', 'ecomCustomers'],
  ['tag', 'tags'],
])(
  'deletes %s through Dex after an ambiguous retry',
  async (resource, collection) => {
    const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
    if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running Dex service');
    const calls: string[] = [];
    const server = createServer((request, response) => {
      calls.push(request.method + ' ' + request.url);
      if (request.headers['api-token'] !== 'synthetic-api-key') {
        response.writeHead(401).end();
        return;
      }
      if (calls.length === 1) {
        response.writeHead(503).end();
        return;
      }
      if (calls.length === 2) {
        response.writeHead(404).end('{"errors":["absent"]}');
        return;
      }
      response.writeHead(200).end('{}');
    });
    server.listen(0, '127.0.0.1');
    await once(server, 'listening');
    const address = server.address();
    if (!address || typeof address === 'string') throw new Error('ActiveCampaign fixture port unavailable');
    const directory = await mkdtemp(join(tmpdir(), 'dex-activecampaign-ts-integration-'));
    const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
    const provider = new ActiveCampaignClient(
      { baseUrl: `http://127.0.0.1:${address.port}/api/3` },
      {
        resolve: async () => ({ apiKey: new SecretString('synthetic-api-key') }),
      },
    );
    const connection = newConnection(provider, { provider: 'activecampaign', name: ConnectionName });
    const flow = new ResourceDeletionFlow(connection);
    const registry = new Registry([flow]);
    const worker = new Worker(registry, cache, { serverAddress: dexAddress });
    const client = new Client(registry, cache, { serverAddress: dexAddress });
    try {
      await worker.start();
      await worker.waitPullRegistered({ timeoutMs: 30_000 });
      const flowId = 'activecampaign-delete-' + randomUUID();
      await client.startFlow(flow, flowId, { resource, resourceId: '718' });
      const result = await client.waitForFlow(flowId, 40_000);
      expect(result.status, result.errorMessage).toBe('completed');
      expect(result.singleOutput(stringCodec)).toBe('718');
      expect(calls).toEqual(Array(3).fill('DELETE /api/3/' + collection + '/718'));
    } finally {
      await client.close();
      await worker.close();
      cache.close();
      await rm(directory, { recursive: true, force: true });
      await new Promise<void>((resolve) => server.close(() => resolve()));
    }
  },
  60_000,
);

interface RecordedWrite {
  input: Record<string, string>;
  expected: { output: { id: string } };
  exchanges: { method: string; path: string; body: string; status: number }[];
}
it.each([
  ['updateAccount', 'account', 'accountId', 'name', 'account', 'name'],
  ['updateAccountContact', 'accountContact', 'associationId', 'jobTitle', 'accountContact', 'jobTitle'],
  ['updateConnection', 'connection', 'connectionId', 'name', 'connection', 'name'],
  ['updateContact', 'contact', 'contactId', 'firstName', 'contact', 'firstName'],
  ['syncContact', 'contactByEmail', '', 'email', 'contact', 'email'],
  ['updateDeal', 'deal', 'dealId', 'title', 'deal', 'title'],
  ['updateDealNote', 'dealNote', 'dealId', 'text', 'note', 'note'],
  ['updateEcommerceCustomer', 'ecommerceCustomer', 'customerId', 'externalId', 'ecomCustomer', 'externalid'],
  ['updateTag', 'tag', 'tagId', 'name', 'tag', 'tag'],
])(
  'retries %s with identical fields and returns the Dex receipt',
  async (operation, resource, idField, inputField, envelope, wireField) => {
    const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
    if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running Dex service');
    const scenario = recordings.find((entry) => entry.name === operation + '-success') as
      (RecordedRead & RecordedWrite) | undefined;
    if (!scenario) throw new Error('missing Go recording for ' + operation);
    const [exchange] = scenario.exchanges as RecordedWrite['exchanges'];
    if (!exchange) throw new Error('missing recorded exchange');
    const selection = {
      resource,
      replacement: scenario.input[inputField]!,
      resourceId: scenario.input[idField] ?? '',
      noteId: scenario.input.noteId ?? '',
      tagDescription: scenario.input.description ?? '',
    };
    const fields = {
      [wireField]: selection.replacement,
      ...(resource === 'tag' ? { tagType: 'contact', description: selection.tagDescription } : {}),
    };
    const calls: unknown[] = [];
    const server = createServer(async (request, response) => {
      const chunks: Buffer[] = [];
      for await (const chunk of request) chunks.push(Buffer.from(chunk));
      calls.push([
        request.method,
        request.url,
        JSON.parse(Buffer.concat(chunks).toString()),
        request.headers['content-type'],
        request.headers['idempotency-key'],
        request.headers['api-token'] === 'synthetic-api-key',
      ]);
      if (calls.length === 1) {
        response.writeHead(503).end();
        return;
      }
      response.writeHead(exchange.status).end(exchange.body);
    });
    server.listen(0, '127.0.0.1');
    await once(server, 'listening');
    const address = server.address();
    if (!address || typeof address === 'string') throw new Error('ActiveCampaign fixture port unavailable');
    const directory = await mkdtemp(join(tmpdir(), 'dex-activecampaign-ts-integration-'));
    const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
    const provider = new ActiveCampaignClient(
      { baseUrl: `http://127.0.0.1:${address.port}/api/3` },
      {
        resolve: async () => ({ apiKey: new SecretString('synthetic-api-key') }),
      },
    );
    const connection = newConnection(provider, { provider: 'activecampaign', name: ConnectionName });
    const flow = new ResourceUpdateFlow(connection);
    const registry = new Registry([flow]);
    const worker = new Worker(registry, cache, { serverAddress: dexAddress });
    const client = new Client(registry, cache, { serverAddress: dexAddress });
    try {
      await worker.start();
      await worker.waitPullRegistered({ timeoutMs: 30_000 });
      const flowId = 'activecampaign-write-' + randomUUID();
      await client.startFlow(flow, flowId, selection);
      const outcome = await client.waitForFlow(flowId, 40000);
      expect(outcome.status, outcome.errorMessage).toBe('completed');
      const receipt =
        outcome.singleOutput(
          jsonCodec<{
            callId: string;
            idempotencyKey: string;
            provider: string;
            providerObjectId: string;
            observedAt: string;
          }>(),
        );
      expect(receipt.callId).toBeTruthy();
      expect(receipt.idempotencyKey).toBe(receipt.callId);
      expect(receipt.provider).toBe('activecampaign');
      expect(receipt.providerObjectId).toBe(scenario.expected.output.id);
      expect(receipt.observedAt).toBeTruthy();
      expect(calls).toEqual(
        Array(2).fill([
          exchange.method,
          '/api/3' + exchange.path,
          { [envelope]: fields },
          'application/json',
          undefined,
          true,
        ]),
      );
    } finally {
      await client.close();
      await worker.close();
      cache.close();
      await rm(directory, { recursive: true, force: true });
      await new Promise<void>((resolve) => server.close(() => resolve()));
    }
  },
  60_000,
);

interface RecordedMutation {
  name: string;
  operation: string;
  input: { contactId: string; tagId?: string; listId?: string };
  expected: { output: { id?: string; associationId?: string; storeOrderId?: string } };
  exchanges: {
    method: string;
    path: string;
    query?: Record<string, string[]>;
    requestBody?: unknown;
    status: number;
    body?: string;
  }[];
}
it.each([
  'upsertEcommerceOrder-omit-lines',
  'upsertEcommerceOrder-empty-lines',
  'upsertEcommerceOrder-multiple-escaped-lines',
  'upsertEcommerceOrder-temporary-then-confirmed',
  'upsertEcommerceOrder-unproven-then-confirmed',
  'createAccount-server-retry-confirmed',
  'createAccountContact-server-retry-confirmed',
  'createConnection-server-retry-confirmed',
  'createDeal-server-retry-confirmed',
  'createDealNote-server-retry-confirmed',
  'createEcommerceCustomer-server-retry-confirmed',
  'createTag-server-retry-confirmed',
  'createDeal-maximum-value',
  'createAccount-response-lost-then-confirmed',
  'applyTagToContact-success',
  'removeTagFromContact-success',
  'subscribeContactToList-already-at-target',
  'unsubscribeContactFromList-already-absent',
  'subscribeContactToList-recover-after-500',
  'unsubscribeContactFromList-recover-after-503',
])(
  'runs %s across the Dex Worker and returns the mutation receipt',
  async (scenarioName) => {
    const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
    if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running Dex service');
    const scenario = recordings.find((entry) => entry.name === scenarioName) as
      | RecordedMutation
      | undefined;
    if (!scenario) throw new Error('missing mutation recording');
    const selection = {
      action: scenario.operation,
      contactId: scenario.input.contactId,
      targetId: scenario.input.listId ?? scenario.input.tagId!,
    };
    const calls: unknown[] = [];
    const server = createServer(async (request, response) => {
      const chunks: Buffer[] = [];
      for await (const chunk of request) chunks.push(Buffer.from(chunk));
      const body = Buffer.concat(chunks).toString();
      const url = new URL(request.url!, 'http://localhost');
      const exchange = scenario.exchanges[calls.length];
      calls.push([
        request.method,
        url.pathname,
        Object.fromEntries(url.searchParams),
        body ? parseExactIntegerJSON(body) : undefined,
        request.headers['idempotency-key'],
        request.headers['api-token'] === 'synthetic-api-key',
      ]);
      response.writeHead(exchange?.status ?? 500).end(exchange?.body ?? '');
    });
    server.listen(0, '127.0.0.1');
    await once(server, 'listening');
    const address = server.address();
    if (!address || typeof address === 'string') throw new Error('ActiveCampaign fixture port unavailable');
    const directory = await mkdtemp(join(tmpdir(), 'dex-activecampaign-ts-integration-'));
    const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
    const provider = new ActiveCampaignClient(
      { baseUrl: `http://127.0.0.1:${address.port}/api/3` },
      {
        resolve: async () => ({ apiKey: new SecretString('synthetic-api-key') }),
      },
    );
    const connection = newConnection(provider, { provider: 'activecampaign', name: ConnectionName });
    const orderFlow = new StoreOrderFlow(connection);
    const creationFlow = new ResourceCreationFlow(connection);
    const membershipFlow = new ContactMembershipFlow(connection);
    const registry = new Registry([creationFlow, membershipFlow, orderFlow]);
    const worker = new Worker(registry, cache, { serverAddress: dexAddress });
    const client = new Client(registry, cache, { serverAddress: dexAddress });
    try {
      await worker.start();
      await worker.waitPullRegistered({ timeoutMs: 30_000 });
      const flowId = 'activecampaign-write-' + randomUUID();
      if (scenario.operation === 'upsertEcommerceOrder') {
        await client.startFlow(orderFlow, flowId, UpsertEcommerceOrderInputSchema.parse(scenario.input));
      } else if (scenario.operation.startsWith('create')) {
        const request: CreationRequest = { [scenario.operation]: scenario.input };
        await client.startFlow(creationFlow, flowId, request);
      } else {
        await client.startFlow(membershipFlow, flowId, selection);
      }
      const outcome = await client.waitForFlow(flowId, 40000);
      expect(outcome.status, outcome.errorMessage).toBe('completed');
      const receipt =
        outcome.singleOutput(
          jsonCodec<{
            callId: string;
            idempotencyKey: string;
            provider: string;
            providerObjectId: string;
            observedAt: string;
          }>(),
        );
      expect(receipt.callId).toBeTruthy();
      expect(receipt.idempotencyKey).toBe(receipt.callId);
      expect(receipt.provider).toBe('activecampaign');
      expect(receipt.providerObjectId ?? '').toBe(
        scenario.expected.output.id ??
          scenario.expected.output.associationId ??
          scenario.expected.output.storeOrderId ??
          selection.contactId + ':' + selection.targetId,
      );
      expect(calls).toEqual(
        scenario.exchanges.map((e) => [
          e.method,
          '/api/3' + e.path,
          Object.fromEntries(Object.entries(e.query ?? {}).map(([k, v]) => [k, v[0]])),
          e.requestBody,
          undefined,
          true,
        ]),
      );
    } finally {
      await client.close();
      await worker.close();
      cache.close();
      await rm(directory, { recursive: true, force: true });
      await new Promise<void>((resolve) => server.close(() => resolve()));
    }
  },
  60_000,
);
