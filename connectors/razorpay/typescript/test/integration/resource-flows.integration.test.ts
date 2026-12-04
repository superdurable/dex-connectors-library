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
import { RazorpayClient } from '../../src/client.js';
import { exactIntegerJSONCodec, parseExactIntegerJSON, newConnection, ListPaymentLinksInputSchema, GetPaymentLinkInputSchema, CreatePaymentLinkInputSchema, CancelPaymentLinkInputSchema, ListRefundsInputSchema, GetRefundInputSchema, CreateNormalRefundInputSchema, ListPaymentsInputSchema, CapturePaymentInputSchema, ListOrdersInputSchema, GetOrderInputSchema, CreateOrderInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/payment-inspection/flow.js';
import { ListPaymentLinksFlow, GetPaymentLinkFlow, CreatePaymentLinkFlow, CancelPaymentLinkFlow, ListRefundsFlow, GetRefundFlow, CreateNormalRefundFlow, ListPaymentsFlow, CapturePaymentFlow, ListOrdersFlow, GetOrderFlow, CreateOrderFlow } from '../../examples/payment-inspection/operations.js';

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

it('runs Razorpay resource Flows through a Dex Worker and retries creation', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/razorpay/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'listPaymentLinks-success',
    'getPaymentLink-success',
    'createPaymentLink-success',
    'cancelPaymentLink-success',
    'listRefunds-listed',
    'getRefund-found',
    'createNormalRefund-created',
    'listPayments-listed',
    'capturePayment-captured',
    'listOrders-listed',
    'getOrder-found',
    'createOrder-large-amount-created',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} /api${exchange.path}`, exchange];
  }));
  const retryTargets = new Map([['POST /api/orders', 503], ['POST /api/payments/pay_DG4ZdRK8ZnXC3k/refund', 409]]);
  const stableKeys = new Map<string, string>();
  const received: string[] = [];
  const provider = new RazorpayClient({ baseUrl: 'http://127.0.0.1:12345/api' }, {
    resolve: async () => ({ keyId: new SecretString('rzp_test_1234567890'), keySecret: new SecretString('sample-razorpay-secret') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${decodeURIComponent(url.pathname)}`;
      const response = replies.get(target);
      if (!response) throw new Error('no Razorpay fixture for ' + url.pathname);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        const observed = headers.get(header.toLowerCase());
        if (header.toLowerCase() === 'x-refund-idempotency') {
          expect(observed).toMatch(/^[0-9a-f-]{36}$/);
          retainKey(stableKeys, 'refundKey', observed!);
        } else {
          expect(observed).toBe(values[0]);
        }
      }
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body = request.body
        ? parseExactIntegerJSON(Buffer.from(request.body).toString()) as Record<string, unknown> : undefined;
      let expected = response.requestBody as Record<string, unknown> | undefined;
      let responseBody = response.body;
      for (const field of ['receipt', 'reference_id']) {
        const original = expected?.[field];
        if (typeof original !== 'string') continue;
        const actual = body?.[field];
        expect(actual).toMatch(/^dex_[0-9a-f]{32}$/);
        retainKey(stableKeys, field, actual as string);
        expected = { ...expected, [field]: actual };
        responseBody = responseBody.replace(original, actual as string);
      }
      expect(body).toEqual(expected);
      received.push(target);
      const retryStatus = retryTargets.get(target);
      if (retryStatus && received.filter(item => item === target).length === 1) {
        return { status: retryStatus, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: response.headers, body: Buffer.from(responseBody) };
    },
  });
  const connection = newConnection(provider, { provider: 'razorpay', name: ConnectionName });
  const listPaymentLinks = new ListPaymentLinksFlow(connection);
  const getPaymentLink = new GetPaymentLinkFlow(connection);
  const createPaymentLink = new CreatePaymentLinkFlow(connection);
  const cancelPaymentLink = new CancelPaymentLinkFlow(connection);
  const listRefunds = new ListRefundsFlow(connection);
  const getRefund = new GetRefundFlow(connection);
  const createNormalRefund = new CreateNormalRefundFlow(connection);
  const listPayments = new ListPaymentsFlow(connection);
  const capturePayment = new CapturePaymentFlow(connection);
  const listOrders = new ListOrdersFlow(connection);
  const getOrder = new GetOrderFlow(connection);
  const createOrder = new CreateOrderFlow(connection);
  const registry = new Registry([listPaymentLinks, getPaymentLink, createPaymentLink, cancelPaymentLink, listRefunds, getRefund, createNormalRefund, listPayments, capturePayment, listOrders, getOrder, createOrder]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-razorpay-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, listPaymentLinks, ListPaymentLinksInputSchema.parse, cases.get('listPaymentLinks')!);
    await verifyFlow(client, getPaymentLink, GetPaymentLinkInputSchema.parse, cases.get('getPaymentLink')!);
    await verifyFlow(client, createPaymentLink, CreatePaymentLinkInputSchema.parse, cases.get('createPaymentLink')!, () => ({ referenceId: stableKeys.get('reference_id') }));
    await verifyFlow(client, cancelPaymentLink, CancelPaymentLinkInputSchema.parse, cases.get('cancelPaymentLink')!);
    await verifyFlow(client, listRefunds, ListRefundsInputSchema.parse, cases.get('listRefunds')!);
    await verifyFlow(client, getRefund, GetRefundInputSchema.parse, cases.get('getRefund')!);
    await verifyFlow(client, createNormalRefund, CreateNormalRefundInputSchema.parse, cases.get('createNormalRefund')!);
    await verifyFlow(client, listPayments, ListPaymentsInputSchema.parse, cases.get('listPayments')!);
    await verifyFlow(client, capturePayment, CapturePaymentInputSchema.parse, cases.get('capturePayment')!);
    await verifyFlow(client, listOrders, ListOrdersInputSchema.parse, cases.get('listOrders')!);
    await verifyFlow(client, getOrder, GetOrderInputSchema.parse, cases.get('getOrder')!);
    await verifyFlow(client, createOrder, CreateOrderInputSchema.parse, cases.get('createOrder')!, () => ({ receipt: stableKeys.get('receipt') }));
    expect(received.sort()).toEqual([...replies.keys(), ...retryTargets.keys()].sort());
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

function retainKey(keys: Map<string, string>, field: string, observed: string) {
  const previous = keys.get(field);
  if (previous === undefined) keys.set(field, observed);
  else expect(observed).toBe(previous);
}

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario,
  dynamicFields: () => Record<string, unknown> = () => ({})) {
  const flowID = `razorpay-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  const expected = { ...scenario.expected.output as Record<string, unknown>, ...dynamicFields() };
  expect(result.singleOutput(exactIntegerJSONCodec<unknown>())).toEqual(expected);
}
