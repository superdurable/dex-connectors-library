// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString, StaticCredentialProvider } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, loadScenarios, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';
import * as paddle from '../../src/index.js';
import { ConnectionName } from '../../examples/transaction-inspection/flow.js';
import * as flows from '../../examples/transaction-inspection/operations.js';

it('runs Paddle reads through a real Dex Worker', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../conformance/connectors/paddle/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'paddle', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { apiKey: new SecretString('sample-paddle-api-key') }]]);
  const provider = new paddle.PaddleClient({ baseUrl: 'http://127.0.0.1:8848/api' }, credentials, {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const connection = paddle.newConnection(provider, reference);
  const listCustomers = new flows.ListCustomersFlow(connection);
  const getCustomer = new flows.GetCustomerFlow(connection);
  const listDiscounts = new flows.ListDiscountsFlow(connection);
  const getDiscount = new flows.GetDiscountFlow(connection);
  const listProducts = new flows.ListProductsFlow(connection);
  const getProduct = new flows.GetProductFlow(connection);
  const listPrices = new flows.ListPricesFlow(connection);
  const getPrice = new flows.GetPriceFlow(connection);
  const listTransactions = new flows.ListTransactionsFlow(connection);
  const listSubscriptions = new flows.ListSubscriptionsFlow(connection);
  const getSubscription = new flows.GetSubscriptionFlow(connection);
  const registry = new Registry([
    listCustomers,
    getCustomer,
    listDiscounts,
    getDiscount,
    listProducts,
    getProduct,
    listPrices,
    getPrice,
    listTransactions,
    listSubscriptions,
    getSubscription,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-paddle-reads-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(listCustomers, paddle.ListCustomersInputSchema.parse, byName.get('listCustomers-listed')!);
    await verify(getCustomer, paddle.CustomerIDInputSchema.parse, byName.get('getCustomer-found')!);
    await verify(listDiscounts, paddle.ListDiscountsInputSchema.parse, byName.get('listDiscounts-listed')!);
    await verify(getDiscount, paddle.DiscountIDInputSchema.parse, byName.get('getDiscount-found')!);
    await verify(listProducts, paddle.ListProductsInputSchema.parse, byName.get('listProducts-nextCursor')!);
    await verify(getProduct, paddle.ProductIDInputSchema.parse, byName.get('getProduct-found')!);
    await verify(listPrices, paddle.ListPricesInputSchema.parse, byName.get('listPrices-listed')!);
    await verify(getPrice, paddle.PriceIDInputSchema.parse, byName.get('getPrice-found')!);
    await verify(listTransactions, paddle.ListTransactionsInputSchema.parse, byName.get('listTransactions-listed')!);
    await verify(listSubscriptions, paddle.ListSubscriptionsInputSchema.parse, byName.get('listSubscriptions-listed')!);
    await verify(getSubscription, paddle.SubscriptionIDInputSchema.parse, byName.get('getSubscription-nanosecondRenewalTime')!);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '/api');
    const id = `paddle-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
  }

}, 120_000);
