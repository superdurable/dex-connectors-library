// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, type ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { BrevoClient } from '../src/client.js';
import * as models from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/brevo/scenarios.json', import.meta.url), { exactIntegerInputs: true });
const connection = { provider: 'brevo', name: 'brevo' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeBrevo));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeBrevo(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const sender = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new BrevoClient({ baseUrl: 'http://127.0.0.1:12345/v3' }, {
    resolve: async () => ({ apiKey: new SecretString(scenario.name.endsWith('-missing-credentials') ? '' : 'brevo-test-key') }),
  }, { send: sender });
  const call = scenarioCall(scenario, connection, 'brevo', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'createOrUpdateContact') return productionMutation(client.createOrUpdateContact(), call, models.CreateOrUpdateContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getContact') return client.getContact().invoke(call, models.GetContactInputSchema.parse(scenario.input));
  if (scenario.operation === 'createContact') return productionMutation(client.createContact(), call, models.CreateContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listContacts') return client.listContacts().invoke(call, models.ListContactsInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateContact') return productionMutation(client.updateContact(), call, models.UpdateContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteContact') return productionMutation(client.deleteContact(), call, models.DeleteContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listAttributes') return client.listAttributes().invoke(call, models.ListAttributesInputSchema.parse(scenario.input));
  if (scenario.operation === 'createAttribute') return productionMutation(client.createAttribute(), call, models.CreateAttributeInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateAttribute') return productionMutation(client.updateAttribute(), call, models.UpdateAttributeInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteAttribute') return productionMutation(client.deleteAttribute(), call, models.DeleteAttributeInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listSenders') return client.listSenders().invoke(call, models.ListSendersInputSchema.parse(scenario.input));
  if (scenario.operation === 'createSender') return productionMutation(client.createSender(), call, models.CreateSenderInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateSender') return productionMutation(client.updateSender(), call, models.UpdateSenderInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteSender') return productionMutation(client.deleteSender(), call, models.DeleteSenderInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendEmail') return productionMutation(client.sendEmail(), call, models.SendEmailInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendTemplateEmail') return productionMutation(client.sendTemplateEmail(), call, models.SendTemplateEmailInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Brevo operation ${scenario.operation}`);
}
