// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { afterAll, beforeAll, it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { BraintreeClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/braintree/scenarios.json', import.meta.url));
const connection = { provider: 'braintree', name: 'braintree' };
let evidenceDirectory: string;
beforeAll(async () => {
  evidenceDirectory = await mkdtemp(join(tmpdir(), 'braintree-conformance-'));
  await writeFile(join(evidenceDirectory, 'sample.pdf'), '%PDF-1.4\n1 0 obj\n<<>>\nendobj\n%%EOF\n');
});
afterAll(async () => { if (evidenceDirectory) await rm(evidenceDirectory, { recursive: true, force: true }); });
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeBraintree, ''));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeBraintree(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { publicKey: string; privateKey: SecretString }]> = [[connection, { publicKey: 'sample-public-key', privateKey: new SecretString('sample-private-key') }]];
  const client = new BraintreeClient({ baseUrl: 'http://127.0.0.1:12345', evidenceDirectory }, new StaticCredentialProvider(credentials), {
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
  if (scenario.operation === 'acceptDispute') return productionMutation(client.acceptDispute(), call, models.GetDisputeInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createDisputeTextEvidence') return productionMutation(client.createDisputeTextEvidence(), call, models.CreateDisputeTextEvidenceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createDisputeFileEvidence') return productionMutation(client.createDisputeFileEvidence(), call, models.CreateDisputeFileEvidenceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'finalizeDispute') return productionMutation(client.finalizeDispute(), call, models.GetDisputeInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'vaultPaymentMethod') return productionMutation(client.vaultPaymentMethod(), call, models.VaultPaymentMethodInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateCreditCardCardholderName') return productionMutation(client.updateCreditCardCardholderName(), call, models.UpdateCreditCardCardholderNameInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateCreditCardExpirationDate') return productionMutation(client.updateCreditCardExpirationDate(), call, models.UpdateCreditCardExpirationDateInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateCreditCardBillingAddress') return productionMutation(client.updateCreditCardBillingAddress(), call, models.UpdateCreditCardBillingAddressInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createCustomer') return productionMutation(client.createCustomer(), call, models.CreateCustomerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Braintree operation ${scenario.operation}`);
}
