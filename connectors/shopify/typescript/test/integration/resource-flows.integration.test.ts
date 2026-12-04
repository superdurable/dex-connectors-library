// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { createHash, randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { ShopifyClient } from '../../src/client.js';
import { exactIntegerJSONCodec, parseExactIntegerJSON, newConnection, CountOrdersInputSchema, CreateOrderInputSchema, CreateProductInputSchema, DeleteOrderInputSchema, DeleteProductInputSchema, GetProductInputSchema, ListOrdersInputSchema, ListProductsInputSchema, UpdateOrderInputSchema, UpdateProductInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/order-read/flow/workflow.js';
import { ListOrdersFlow, CountOrdersFlow, CreateOrderFlow, UpdateOrderFlow, DeleteOrderFlow, GetProductFlow, ListProductsFlow, CreateProductFlow, UpdateProductFlow, DeleteProductFlow } from '../../examples/order-read/operations.js';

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

it('runs Shopify resource Flows through a Dex Worker and retries creation', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/shopify/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set(
[
    "listOrders-cursor",
    "countOrders-success",
    "createOrder-success",
    "updateOrder-success",
    "deleteOrder-success",
    "getProduct-exact-id",
    "listProducts-cursor",
    "createProduct-success",
    "updateProduct-success",
    "deleteProduct-success"
]
  );
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  const retryTargets = new Set(['POST /orders.json']);
  const orderMarkers: string[] = [];
  const received: string[] = [];
  const provider = new ShopifyClient({ shopSubdomain: 'test-shop' }, {
    resolve: async () => ({ accessToken: new SecretString('test-token') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${url.pathname.replace(/^\/admin\/api\/2026-10/, '')}`;
      const response = replies.get(target);
      if (!response) throw new Error('no Shopify fixture for ' + url.pathname);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body: unknown = request.body ? parseExactIntegerJSON(Buffer.from(request.body).toString()) : undefined;
      if (target === 'POST /orders.json') {
        const payload = body as { order: { note_attributes: { name: string; value: string }[] } };
        const expected = response.requestBody as typeof payload;
        const marker = payload.order.note_attributes[0]!;
        expect(marker.name).toBe('dex_call_id');
        expect(marker.value).toBeTruthy();
        if (orderMarkers.length) expect(marker.value).toBe(orderMarkers[0]);
        orderMarkers.push(marker.value);
        marker.value = expected.order.note_attributes[0]!.value;
      }
      if (target === 'POST /products.json') {
        const payload = body as { product: { tags: string; handle: string } };
        const expected = response.requestBody as typeof payload;
        const callID = payload.product.tags.split('dex_call_id:')[1];
        expect(callID).toBeTruthy();
        expect(payload.product.handle).toBe('dex-' + createHash('sha256').update(callID!).digest('hex'));
        payload.product.handle = expected.product.handle;
        payload.product.tags = expected.product.tags;
      }
      expect(body).toEqual(response.requestBody);
      expect(headers.get('idempotency-key')).toBeUndefined();
      received.push(target);
      if (retryTargets.has(target) && received.filter(item => item === target).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      const responseHeaders = Object.fromEntries(Object.entries(response.headers)
        .map(([header, values]) => [header.toLowerCase(), values]));
      return { status: response.status, headers: responseHeaders, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'shopify', name: ConnectionName });
  const listOrders = new ListOrdersFlow(connection);
  const countOrders = new CountOrdersFlow(connection);
  const createOrder = new CreateOrderFlow(connection);
  const updateOrder = new UpdateOrderFlow(connection);
  const deleteOrder = new DeleteOrderFlow(connection);
  const getProduct = new GetProductFlow(connection);
  const listProducts = new ListProductsFlow(connection);
  const createProduct = new CreateProductFlow(connection);
  const updateProduct = new UpdateProductFlow(connection);
  const deleteProduct = new DeleteProductFlow(connection);
  const registry = new Registry([listOrders, countOrders, createOrder, updateOrder, deleteOrder, getProduct, listProducts, createProduct, updateProduct, deleteProduct]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-shopify-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, listOrders, ListOrdersInputSchema.parse, cases.get('listOrders')!);
    await verifyFlow(client, countOrders, CountOrdersInputSchema.parse, cases.get('countOrders')!);
    await verifyFlow(client, createOrder, CreateOrderInputSchema.parse, cases.get('createOrder')!);
    await verifyFlow(client, updateOrder, UpdateOrderInputSchema.parse, cases.get('updateOrder')!);
    await verifyFlow(client, deleteOrder, DeleteOrderInputSchema.parse, cases.get('deleteOrder')!);
    await verifyFlow(client, getProduct, GetProductInputSchema.parse, cases.get('getProduct')!);
    await verifyFlow(client, listProducts, ListProductsInputSchema.parse, cases.get('listProducts')!);
    await verifyFlow(client, createProduct, CreateProductInputSchema.parse, cases.get('createProduct')!);
    await verifyFlow(client, updateProduct, UpdateProductInputSchema.parse, cases.get('updateProduct')!);
    await verifyFlow(client, deleteProduct, DeleteProductInputSchema.parse, cases.get('deleteProduct')!);
    expect(received.sort()).toEqual([...replies.keys(), ...retryTargets].sort());
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario) {
  const flowID = `shopify-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput(exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
}
