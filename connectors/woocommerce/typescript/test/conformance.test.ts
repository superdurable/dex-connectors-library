// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, invokeProductionMutation, type ExchangeRecorder, loadScenarios, replay, scenarioCall, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { WooCommerceClient } from '../src/client.js';
import { GetOrderInputSchema, ListOrdersInputSchema, CreateCustomerInputSchema, CreateOrderInputSchema, CreateProductInputSchema, DeleteCustomerInputSchema, DeleteOrderInputSchema, DeleteProductInputSchema, GetCustomerInputSchema, GetProductInputSchema, ListCustomersInputSchema, ListProductsInputSchema, UpdateCustomerInputSchema, UpdateOrderInputSchema, UpdateProductInputSchema } from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/woocommerce/scenarios.json', import.meta.url), { exactIntegerInputs: true });
const connection = { provider: 'woocommerce', name: 'woocommerce' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeWooCommerce, '/shop'));

async function invokeWooCommerce(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const sender = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new WooCommerceClient({ storeUrl: 'http://localhost/shop' }, {
    resolve: async () => ({ consumerKey: new SecretString('ck_test'), consumerSecret: new SecretString('cs_test') }),
  }, { send: sender });
  const call = scenarioCall(scenario, connection, 'woocommerce', context, {
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  }) as Call;
  if (scenario.operation === 'listOrders') return client.listOrders().invoke(call, ListOrdersInputSchema.parse(scenario.input));
  if (scenario.operation === 'getOrder') return client.getOrder().invoke(call, GetOrderInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteOrder') return productionMutation(client.deleteOrder(), call, DeleteOrderInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteProduct') return productionMutation(client.deleteProduct(), call, DeleteProductInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateProduct') return productionMutation(client.updateProduct(), call, UpdateProductInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createProduct') return productionMutation(client.createProduct(), call, CreateProductInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getProduct') return client.getProduct().invoke(call, GetProductInputSchema.parse(scenario.input));
  if (scenario.operation === 'listProducts') return client.listProducts().invoke(call, ListProductsInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteCustomer') return productionMutation(client.deleteCustomer(), call, DeleteCustomerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateCustomer') return productionMutation(client.updateCustomer(), call, UpdateCustomerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createCustomer') return productionMutation(client.createCustomer(), call, CreateCustomerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getCustomer') return client.getCustomer().invoke(call, GetCustomerInputSchema.parse(scenario.input));
  if (scenario.operation === 'listCustomers') return client.listCustomers().invoke(call, ListCustomersInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateOrder') return productionMutation(client.updateOrder(), call, UpdateOrderInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createOrder') return productionMutation(client.createOrder(), call, CreateOrderInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown WooCommerce operation ${scenario.operation}`);
}

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
