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
import { WaveClient } from '../../src/client.js';
import { exactIntegerJSONCodec, parseExactIntegerJSON, newConnection, ApproveInvoiceInputSchema, ArchiveProductInputSchema, CreateCustomerInputSchema, CreateInvoiceInputSchema, CreateProductInputSchema, DeleteCustomerInputSchema, DeleteInvoiceInputSchema, GetInvoiceInputSchema, GetProductInputSchema, ListCustomersInputSchema, ListInvoicesInputSchema, ListProductsInputSchema, SendInvoiceInputSchema, UpdateCustomerInputSchema, UpdateInvoiceInputSchema, UpdateProductInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/customer-read/flow.js';
import { ListCustomersFlow, CreateCustomerFlow, UpdateCustomerFlow, DeleteCustomerFlow, ListProductsFlow, GetProductFlow, CreateProductFlow, UpdateProductFlow, ArchiveProductFlow, ListInvoicesFlow, GetInvoiceFlow, CreateInvoiceFlow, UpdateInvoiceFlow, ApproveInvoiceFlow, DeleteInvoiceFlow, SendInvoiceFlow } from '../../examples/customer-read/operations.js';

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

it('runs Wave Flows with a retry after an ambiguous customer creation', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/wave/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'listCustomers-exact-integer-pagination',
    'createCustomer-unknown-resend-success',
    'updateCustomer-success',
    'deleteCustomer-success',
    'listProducts-success',
    'getProduct-success',
    'createProduct-success',
    'updateProduct-exact-decimal-price',
    'archiveProduct-success',
    'listInvoices-success',
    'getInvoice-success',
    'createInvoice-success',
    'updateInvoice-success',
    'approveInvoice-success',
    'deleteInvoice-success',
    'sendInvoice-success',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const pending: ResourceScenario['exchanges'] = [];
  const provider = new WaveClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ accessToken: new SecretString('sample-wave-access-token') }),
  }, {
    send: async request => {
      const response = pending.shift();
      if (!response) throw new TypeError('no Wave fixture for this request');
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
  const connection = newConnection(provider, { provider: 'wave', name: ConnectionName });
  const listCustomers = new ListCustomersFlow(connection);
  const createCustomer = new CreateCustomerFlow(connection);
  const updateCustomer = new UpdateCustomerFlow(connection);
  const deleteCustomer = new DeleteCustomerFlow(connection);
  const listProducts = new ListProductsFlow(connection);
  const getProduct = new GetProductFlow(connection);
  const createProduct = new CreateProductFlow(connection);
  const updateProduct = new UpdateProductFlow(connection);
  const archiveProduct = new ArchiveProductFlow(connection);
  const listInvoices = new ListInvoicesFlow(connection);
  const getInvoice = new GetInvoiceFlow(connection);
  const createInvoice = new CreateInvoiceFlow(connection);
  const updateInvoice = new UpdateInvoiceFlow(connection);
  const approveInvoice = new ApproveInvoiceFlow(connection);
  const deleteInvoice = new DeleteInvoiceFlow(connection);
  const sendInvoice = new SendInvoiceFlow(connection);
  const registry = new Registry([
    listCustomers,
    createCustomer,
    updateCustomer,
    deleteCustomer,
    listProducts,
    getProduct,
    createProduct,
    updateProduct,
    archiveProduct,
    listInvoices,
    getInvoice,
    createInvoice,
    updateInvoice,
    approveInvoice,
    deleteInvoice,
    sendInvoice
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-wave-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, listCustomers, ListCustomersInputSchema.parse, cases.get('listCustomers')!, pending);
    await verifyFlow(client, createCustomer, CreateCustomerInputSchema.parse, cases.get('createCustomer')!, pending);
    await verifyFlow(client, updateCustomer, UpdateCustomerInputSchema.parse, cases.get('updateCustomer')!, pending);
    await verifyFlow(client, deleteCustomer, DeleteCustomerInputSchema.parse, cases.get('deleteCustomer')!, pending);
    await verifyFlow(client, listProducts, ListProductsInputSchema.parse, cases.get('listProducts')!, pending);
    await verifyFlow(client, getProduct, GetProductInputSchema.parse, cases.get('getProduct')!, pending);
    await verifyFlow(client, createProduct, CreateProductInputSchema.parse, cases.get('createProduct')!, pending);
    await verifyFlow(client, updateProduct, UpdateProductInputSchema.parse, cases.get('updateProduct')!, pending);
    await verifyFlow(client, archiveProduct, ArchiveProductInputSchema.parse, cases.get('archiveProduct')!, pending);
    await verifyFlow(client, listInvoices, ListInvoicesInputSchema.parse, cases.get('listInvoices')!, pending);
    await verifyFlow(client, getInvoice, GetInvoiceInputSchema.parse, cases.get('getInvoice')!, pending);
    await verifyFlow(client, createInvoice, CreateInvoiceInputSchema.parse, cases.get('createInvoice')!, pending);
    await verifyFlow(client, updateInvoice, UpdateInvoiceInputSchema.parse, cases.get('updateInvoice')!, pending);
    await verifyFlow(client, approveInvoice, ApproveInvoiceInputSchema.parse, cases.get('approveInvoice')!, pending);
    await verifyFlow(client, deleteInvoice, DeleteInvoiceInputSchema.parse, cases.get('deleteInvoice')!, pending);
    await verifyFlow(client, sendInvoice, SendInvoiceInputSchema.parse, cases.get('sendInvoice')!, pending);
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
  const flowID = `wave-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput(exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
  expect(pending).toHaveLength(0);
}
