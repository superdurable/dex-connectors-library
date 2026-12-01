// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { PayPalClient } from '../src/client.js';
import { CancelPayoutItemInputSchema, CreatePayoutBatchInputSchema, GetOrderInputSchema, GetPayoutBatchInputSchema, GetPayoutItemInputSchema, ListTransactionsInputSchema } from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/paypal/scenarios.json', import.meta.url));
const connection = { provider: 'paypal', name: 'paypal-test' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokePayPal));

async function invokePayPal(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const sender = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new PayPalClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ clientId: 'client-test', clientSecret: new SecretString('secret-test') }),
  }, { send: sender });
  const call = scenarioCall(scenario, connection, 'paypal', context, {
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  }) as Call;
  const mutation = <Input, Output>(operation: Mutation<Input, Output>, input: Input) =>
    invokeProductionMutation(operation, scenario.idempotencyKey!, recording =>
      runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
  switch (scenario.operation) {
    case 'getOrder': return client.getOrder().invoke(call, GetOrderInputSchema.parse(scenario.input));
    case 'listTransactions': return client.listTransactions().invoke(call, ListTransactionsInputSchema.parse(scenario.input));
    case 'getPayoutBatch': return client.getPayoutBatch().invoke(call, GetPayoutBatchInputSchema.parse(scenario.input));
    case 'getPayoutItem': return client.getPayoutItem().invoke(call, GetPayoutItemInputSchema.parse(scenario.input));
    case 'createPayoutBatch': return mutation(client.createPayoutBatch(), CreatePayoutBatchInputSchema.parse(scenario.input));
    case 'cancelPayoutItem': return mutation(client.cancelPayoutItem(), CancelPayoutItemInputSchema.parse(scenario.input));
    default: throw new Error(`unknown PayPal operation ${scenario.operation}`);
  }
}
