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
import { AdyenClient } from '../../src/client.js';
import {
  newConnection,
  exactIntegerJSONCodec,
  parseExactIntegerJSON,
  CreatePaymentLinkInputSchema,
  ExpirePaymentLinkInputSchema,
  ListPaymentMethodsInputSchema,
  LookupCardBrandsByBINInputSchema,
  PaymentModificationInputSchema,
  PaymentReferenceModificationInputSchema,
} from '../../src/index.js';
import { ConnectionName } from '../../examples/payment-link-inspection/flow.js';
import {
  LookupCardBrandsByBINFlow,
  CapturePaymentFlow,
  CancelPaymentFlow,
  RefundPaymentFlow,
  ReversePaymentFlow,
  UpdateAuthorisedAmountFlow,
  ListPaymentMethodsFlow,
  CreatePaymentLinkFlow,
  ExpirePaymentLinkFlow,
} from '../../examples/payment-link-inspection/operations.js';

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
    keyMode: string;
    requestBody?: unknown;
    status: number;
    headers: Record<string, string[]>;
    body: string;
  }[];
}

it('runs Adyen resource Flows through a Dex Worker and retries a create', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/adyen/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'lookupCardBrandsByBIN-success',
    'capturePayment-success',
    'cancelPayment-success',
    'refundPayment-success',
    'reversePayment-success',
    'updateAuthorisedAmount-success',
    'listPaymentMethods-listed',
    'createPaymentLink-exactMinorUnits',
    'expirePaymentLink-expired',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  const createTarget = 'POST /paymentLinks';
  const received: string[] = [];
  const createKeys: string[] = [];
  const provider = new AdyenClient({ baseUrl: 'http://127.0.0.1:12345/v72' }, {
    resolve: async () => ({ apiKey: new SecretString('sample-adyen-api-key') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${decodeURIComponent(url.pathname).replace(/^\/v72/, '')}`;
      const response = replies.get(target);
      if (!response) throw new Error('no Adyen fixture for ' + url.pathname);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body: unknown = request.body ? parseExactIntegerJSON(Buffer.from(request.body).toString()) : undefined;
      expect(body).toEqual(response.requestBody);
      const key = headers.get('idempotency-key');
      if (response.keyMode === 'derived') expect(key).toMatch(/^[0-9a-f-]{36}$/);
      else expect(key).toBeUndefined();
      if (target === createTarget && typeof key === 'string') createKeys.push(key);
      received.push(target);
      if (target === createTarget && received.filter(item => item === target).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'adyen', name: ConnectionName });
  const lookupCardBrandsByBIN = new LookupCardBrandsByBINFlow(connection);
  const capturePayment = new CapturePaymentFlow(connection);
  const cancelPayment = new CancelPaymentFlow(connection);
  const refundPayment = new RefundPaymentFlow(connection);
  const reversePayment = new ReversePaymentFlow(connection);
  const updateAuthorisedAmount = new UpdateAuthorisedAmountFlow(connection);
  const listPaymentMethods = new ListPaymentMethodsFlow(connection);
  const createPaymentLink = new CreatePaymentLinkFlow(connection);
  const expirePaymentLink = new ExpirePaymentLinkFlow(connection);
  const registry = new Registry([
    lookupCardBrandsByBIN,
    capturePayment,
    cancelPayment,
    refundPayment,
    reversePayment,
    updateAuthorisedAmount,
    listPaymentMethods,
    createPaymentLink,
    expirePaymentLink,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-adyen-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, lookupCardBrandsByBIN, LookupCardBrandsByBINInputSchema.parse, cases.get('lookupCardBrandsByBIN')!);
    await verifyFlow(client, capturePayment, PaymentModificationInputSchema.parse, cases.get('capturePayment')!);
    await verifyFlow(client, cancelPayment, PaymentReferenceModificationInputSchema.parse, cases.get('cancelPayment')!);
    await verifyFlow(client, refundPayment, PaymentModificationInputSchema.parse, cases.get('refundPayment')!);
    await verifyFlow(client, reversePayment, PaymentReferenceModificationInputSchema.parse, cases.get('reversePayment')!);
    await verifyFlow(client, updateAuthorisedAmount, PaymentModificationInputSchema.parse, cases.get('updateAuthorisedAmount')!);
    await verifyFlow(client, listPaymentMethods, ListPaymentMethodsInputSchema.parse, cases.get('listPaymentMethods')!);
    await verifyFlow(client, createPaymentLink, CreatePaymentLinkInputSchema.parse, cases.get('createPaymentLink')!);
    await verifyFlow(client, expirePaymentLink, ExpirePaymentLinkInputSchema.parse, cases.get('expirePaymentLink')!);
    expect(createKeys).toHaveLength(2);
    expect(createKeys[0]).toBe(createKeys[1]);
    expect(received.sort()).toEqual([...replies.keys(), createTarget].sort());
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario) {
  const flowID = `adyen-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput(exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
}
