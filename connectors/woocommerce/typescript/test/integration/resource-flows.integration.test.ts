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
import { WooCommerceClient } from '../../src/client.js';
import { exactIntegerJSONCodec, parseExactIntegerJSON, newConnection, CreateCustomerInputSchema, CreateOrderInputSchema, CreateProductInputSchema, DeleteCustomerInputSchema, DeleteOrderInputSchema, DeleteProductInputSchema, GetCustomerInputSchema, GetOrderInputSchema, GetProductInputSchema, ListCustomersInputSchema, ListProductsInputSchema, UpdateCustomerInputSchema, UpdateOrderInputSchema, UpdateProductInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/resource-read/flow/workflow.js';
import { GetOrderFlow, CreateOrderFlow, UpdateOrderFlow, ListCustomersFlow, GetCustomerFlow, CreateCustomerFlow, UpdateCustomerFlow, DeleteCustomerFlow, ListProductsFlow, GetProductFlow, CreateProductFlow, UpdateProductFlow, DeleteProductFlow, DeleteOrderFlow } from '../../examples/resource-read/operations.js';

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

it('runs WooCommerce resource Flows through a Dex Worker and retries creation', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/woocommerce/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set(
[
    "getOrder-success",
    "createOrder-exact-ids",
    "updateOrder-success",
    "listCustomers-success",
    "getCustomer-success",
    "createCustomer-success",
    "updateCustomer-success",
    "deleteCustomer-success",
    "listProducts-success",
    "getProduct-exact-id",
    "createProduct-success",
    "updateProduct-success",
    "deleteProduct-success",
    "deleteOrder-success"
]
  );
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const pending: ResourceScenario['exchanges'] = [];
  const provider = new WooCommerceClient({ storeUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ consumerKey: new SecretString('ck_test'), consumerSecret: new SecretString('cs_test') }),
  }, {
    send: async request => {
      const response = pending.shift();
      if (!response) throw new TypeError('no WooCommerce fixture for this request');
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
  const connection = newConnection(provider, { provider: 'woocommerce', name: ConnectionName });
  const getOrder = new GetOrderFlow(connection);
  const createOrder = new CreateOrderFlow(connection);
  const updateOrder = new UpdateOrderFlow(connection);
  const listCustomers = new ListCustomersFlow(connection);
  const getCustomer = new GetCustomerFlow(connection);
  const createCustomer = new CreateCustomerFlow(connection);
  const updateCustomer = new UpdateCustomerFlow(connection);
  const deleteCustomer = new DeleteCustomerFlow(connection);
  const listProducts = new ListProductsFlow(connection);
  const getProduct = new GetProductFlow(connection);
  const createProduct = new CreateProductFlow(connection);
  const updateProduct = new UpdateProductFlow(connection);
  const deleteProduct = new DeleteProductFlow(connection);
  const deleteOrder = new DeleteOrderFlow(connection);
  const registry = new Registry([getOrder, createOrder, updateOrder, listCustomers, getCustomer, createCustomer, updateCustomer, deleteCustomer, listProducts, getProduct, createProduct, updateProduct, deleteProduct, deleteOrder]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-woocommerce-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, getOrder, GetOrderInputSchema.parse, cases.get('getOrder')!, pending);
    await verifyFlow(client, createOrder, CreateOrderInputSchema.parse, cases.get('createOrder')!, pending);
    await verifyFlow(client, updateOrder, UpdateOrderInputSchema.parse, cases.get('updateOrder')!, pending);
    await verifyFlow(client, listCustomers, ListCustomersInputSchema.parse, cases.get('listCustomers')!, pending);
    await verifyFlow(client, getCustomer, GetCustomerInputSchema.parse, cases.get('getCustomer')!, pending);
    await verifyFlow(client, createCustomer, CreateCustomerInputSchema.parse, cases.get('createCustomer')!, pending);
    await verifyFlow(client, updateCustomer, UpdateCustomerInputSchema.parse, cases.get('updateCustomer')!, pending);
    await verifyFlow(client, deleteCustomer, DeleteCustomerInputSchema.parse, cases.get('deleteCustomer')!, pending);
    await verifyFlow(client, listProducts, ListProductsInputSchema.parse, cases.get('listProducts')!, pending);
    await verifyFlow(client, getProduct, GetProductInputSchema.parse, cases.get('getProduct')!, pending);
    await verifyFlow(client, createProduct, CreateProductInputSchema.parse, cases.get('createProduct')!, pending);
    await verifyFlow(client, updateProduct, UpdateProductInputSchema.parse, cases.get('updateProduct')!, pending);
    await verifyFlow(client, deleteProduct, DeleteProductInputSchema.parse, cases.get('deleteProduct')!, pending);
    await verifyFlow(client, deleteOrder, DeleteOrderInputSchema.parse, cases.get('deleteOrder')!, pending);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario,
  pending: ResourceScenario['exchanges']) {
  if (scenario.operation === 'createOrder') {
    pending.push({ ...scenario.exchanges[0]!, status: 500, headers: {}, body: '' });
  }
  pending.push(...scenario.exchanges);
  const flowID = `woocommerce-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput(exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
  expect(pending).toHaveLength(0);
}
