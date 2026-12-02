// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { PaddleClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, loadScenarios, replay, type ExchangeRecorder, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const operations = new Set([
  'getCustomer',
  'getDiscount',
  'getPrice',
  'getProduct',
  'getSubscription',
  'getTransaction',
  'listCustomers',
  'listDiscounts',
  'listPrices',
  'listProducts',
  'listSubscriptions',
  'listTransactions',
]);
const scenarios = loadScenarios(new URL('../../../../conformance/connectors/paddle/scenarios.json', import.meta.url)).filter(scenario => operations.has(scenario.operation));
const connection = { provider: 'paddle', name: 'paddle' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokePaddle, '/api'));

async function invokePaddle(scenario: Scenario, recorder: ExchangeRecorder) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = [[connection, { apiKey: new SecretString('sample-paddle-api-key') }]];
  const client = new PaddleClient({ baseUrl: 'http://127.0.0.1:12345/api' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call: Call = {
    context: { flowId: 'paddle-conformance', cancellationSignal: new AbortController().signal } as Call['context'],
    id: scenario.callId, connection, operation: { connectorId: 'paddle', operationId: scenario.operation },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
  if (scenario.operation === 'getTransaction') return client.getTransaction().invoke(call, models.GetTransactionInputSchema.parse(scenario.input));
  if (scenario.operation === 'listCustomers') return client.listCustomers().invoke(call, models.ListCustomersInputSchema.parse(scenario.input));
  if (scenario.operation === 'getCustomer') return client.getCustomer().invoke(call, models.CustomerIDInputSchema.parse(scenario.input));
  if (scenario.operation === 'listDiscounts') return client.listDiscounts().invoke(call, models.ListDiscountsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getDiscount') return client.getDiscount().invoke(call, models.DiscountIDInputSchema.parse(scenario.input));
  if (scenario.operation === 'listProducts') return client.listProducts().invoke(call, models.ListProductsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getProduct') return client.getProduct().invoke(call, models.ProductIDInputSchema.parse(scenario.input));
  if (scenario.operation === 'listPrices') return client.listPrices().invoke(call, models.ListPricesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getPrice') return client.getPrice().invoke(call, models.PriceIDInputSchema.parse(scenario.input));
  if (scenario.operation === 'listTransactions') return client.listTransactions().invoke(call, models.ListTransactionsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listSubscriptions') return client.listSubscriptions().invoke(call, models.ListSubscriptionsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getSubscription') return client.getSubscription().invoke(call, models.SubscriptionIDInputSchema.parse(scenario.input));
  throw new Error(`unknown Paddle operation ${scenario.operation}`);
}
