// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { AdyenClient } from '../src/client.js';
import { GetPaymentLinkInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

import {
  CreatePaymentLinkInputSchema,
  ExpirePaymentLinkInputSchema,
  ListPaymentMethodsInputSchema,
  LookupCardBrandsByBINInputSchema,
  PaymentModificationInputSchema,
  PaymentReferenceModificationInputSchema,
} from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/adyen/scenarios.json', import.meta.url),
  { exactIntegerInputs: true });
const connection = { provider: 'adyen', name: 'adyen' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeAdyen, '/v72'));

async function invokeAdyen(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = [[connection, { apiKey: new SecretString('sample-adyen-api-key') }]];
  const client = new AdyenClient({ baseUrl: 'http://127.0.0.1:12345/v72' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'adyen', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'getPaymentLink') return client.getPaymentLink().invoke(call, GetPaymentLinkInputSchema.parse(scenario.input));
  if (scenario.operation === 'lookupCardBrandsByBIN') return client.lookupCardBrandsByBIN().invoke(call, LookupCardBrandsByBINInputSchema.parse(scenario.input));
  if (scenario.operation === 'capturePayment') return productionMutation(client.capturePayment(), call, PaymentModificationInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'cancelPayment') return productionMutation(client.cancelPayment(), call, PaymentReferenceModificationInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'refundPayment') return productionMutation(client.refundPayment(), call, PaymentModificationInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'reversePayment') return productionMutation(client.reversePayment(), call, PaymentReferenceModificationInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateAuthorisedAmount') return productionMutation(client.updateAuthorisedAmount(), call, PaymentModificationInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listPaymentMethods') return client.listPaymentMethods().invoke(call, ListPaymentMethodsInputSchema.parse(scenario.input));
  if (scenario.operation === 'createPaymentLink') return productionMutation(client.createPaymentLink(), call, CreatePaymentLinkInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'expirePaymentLink') return productionMutation(client.expirePaymentLink(), call, ExpirePaymentLinkInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Adyen operation ${scenario.operation}`);
}

function productionMutation<Input, Output>(mutation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(mutation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}
