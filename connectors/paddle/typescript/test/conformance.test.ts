// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { PaddleClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/paddle/scenarios.json', import.meta.url));
const connection = { provider: 'paddle', name: 'paddle' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokePaddle, '/api'));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokePaddle(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = [[connection, { apiKey: new SecretString('sample-paddle-api-key') }]];
  const client = new PaddleClient({ baseUrl: 'http://127.0.0.1:12345/api' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'paddle', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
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
  if (scenario.operation === 'updateCustomer') return productionMutation(client.updateCustomer(), call, models.UpdateCustomerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'archiveCustomer') return productionMutation(client.archiveCustomer(), call, models.CustomerIDInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateDiscount') return productionMutation(client.updateDiscount(), call, models.UpdateDiscountInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'archiveDiscount') return productionMutation(client.archiveDiscount(), call, models.DiscountIDInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateProduct') return productionMutation(client.updateProduct(), call, models.UpdateProductInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'archiveProduct') return productionMutation(client.archiveProduct(), call, models.ProductIDInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updatePrice') return productionMutation(client.updatePrice(), call, models.UpdatePriceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'archivePrice') return productionMutation(client.archivePrice(), call, models.PriceIDInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateTransaction') return productionMutation(client.updateTransaction(), call, models.UpdateTransactionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'cancelTransaction') return productionMutation(client.cancelTransaction(), call, models.GetTransactionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'setNextBillingDate') return productionMutation(client.setNextBillingDate(), call, models.SetNextBillingDateInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createCustomer') return productionMutation(client.createCustomer(), call, models.CreateCustomerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createDiscount') return productionMutation(client.createDiscount(), call, models.CreateDiscountInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createProduct') return productionMutation(client.createProduct(), call, models.CreateProductInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createPrice') return productionMutation(client.createPrice(), call, models.CreatePriceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createTransaction') return productionMutation(client.createTransaction(), call, models.CreateTransactionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Paddle operation ${scenario.operation}`);
}
