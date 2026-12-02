// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { BraintreeClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const operations = new Set([
  'getTransaction',
  'getDispute',
  'searchDisputes',
  'searchTransactions',
  'getCustomer',
  'getPaymentMethod',
  'getRefund',
  'deleteDisputeEvidence',
  'chargePaymentMethod',
  'captureTransaction',
  'voidTransaction',
  'refundTransaction',
  'deletePaymentMethodFromVault',
  'updateCustomer',
  'deleteCustomer',
]);
const scenarios = loadScenarios(new URL('../../../../conformance/connectors/braintree/scenarios.json', import.meta.url)).filter(scenario => operations.has(scenario.operation));
const connection = { provider: 'braintree', name: 'braintree' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeBraintree, ''));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeBraintree(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { publicKey: string; privateKey: SecretString }]> = [[connection, { publicKey: 'sample-public-key', privateKey: new SecretString('sample-private-key') }]];
  const client = new BraintreeClient({ baseUrl: 'http://127.0.0.1:12345' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'braintree', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'getTransaction') return client.getTransaction().invoke(call, models.GetTransactionInputSchema.parse(scenario.input));
  if (scenario.operation === 'getDispute') return client.getDispute().invoke(call, models.GetDisputeInputSchema.parse(scenario.input));
  if (scenario.operation === 'searchDisputes') return client.searchDisputes().invoke(call, models.SearchDisputesInputSchema.parse(scenario.input));
  if (scenario.operation === 'searchTransactions') return client.searchTransactions().invoke(call, models.SearchTransactionsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getCustomer') return client.getCustomer().invoke(call, models.GetCustomerInputSchema.parse(scenario.input));
  if (scenario.operation === 'getPaymentMethod') return client.getPaymentMethod().invoke(call, models.GetPaymentMethodInputSchema.parse(scenario.input));
  if (scenario.operation === 'getRefund') return client.getRefund().invoke(call, models.GetRefundInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteDisputeEvidence') return productionMutation(client.deleteDisputeEvidence(), call, models.DeleteDisputeEvidenceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'chargePaymentMethod') return productionMutation(client.chargePaymentMethod(), call, models.ChargePaymentMethodInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'captureTransaction') return productionMutation(client.captureTransaction(), call, models.CaptureTransactionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'voidTransaction') return productionMutation(client.voidTransaction(), call, models.GetTransactionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'refundTransaction') return productionMutation(client.refundTransaction(), call, models.RefundTransactionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deletePaymentMethodFromVault') return productionMutation(client.deletePaymentMethodFromVault(), call, models.GetPaymentMethodInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateCustomer') return productionMutation(client.updateCustomer(), call, models.UpdateCustomerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteCustomer') return productionMutation(client.deleteCustomer(), call, models.GetCustomerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Braintree operation ${scenario.operation}`);
}
