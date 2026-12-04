// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { KitClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/kit/scenarios.json', import.meta.url), { exactIntegerInputs: true });
const connection = { provider: 'kit', name: 'kit' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeKit, '/v4'));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeKit(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const client = new KitClient({ baseUrl: 'http://127.0.0.1:12345/v4' }, new StaticCredentialProvider([[connection, { apiKey: new SecretString('test-token') }]]), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'kit', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'listSubscribers') return client.listSubscribers().invoke(call, models.ListSubscribersInputSchema.parse(scenario.input));
  if (scenario.operation === 'getSubscriber') return client.getSubscriber().invoke(call, models.GetSubscriberInputSchema.parse(scenario.input));
  if (scenario.operation === 'upsertSubscriber') return productionMutation(client.upsertSubscriber(), call, models.UpsertSubscriberInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listTags') return client.listTags().invoke(call, models.ListTagsInputSchema.parse(scenario.input));
  if (scenario.operation === 'createTag') return productionMutation(client.createTag(), call, models.CreateTagInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'tagSubscriber') return productionMutation(client.tagSubscriber(), call, models.TagSubscriberInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'removeTagFromSubscriber') return productionMutation(client.removeTagFromSubscriber(), call, models.TagSubscriberInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listCustomFields') return client.listCustomFields().invoke(call, models.ListCustomFieldsInputSchema.parse(scenario.input));
  if (scenario.operation === 'createCustomField') return productionMutation(client.createCustomField(), call, models.CreateCustomFieldInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateCustomField') return productionMutation(client.updateCustomField(), call, models.UpdateCustomFieldInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteCustomField') return productionMutation(client.deleteCustomField(), call, models.CustomFieldIDInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listForms') return client.listForms().invoke(call, models.ListFormsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listFormSubscribers') return client.listFormSubscribers().invoke(call, models.ListFormSubscribersInputSchema.parse(scenario.input));
  if (scenario.operation === 'addSubscriberToForm') return productionMutation(client.addSubscriberToForm(), call, models.AddSubscriberToFormInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listSequences') return client.listSequences().invoke(call, models.ListSequencesInputSchema.parse(scenario.input));
  if (scenario.operation === 'listSequenceSubscribers') return client.listSequenceSubscribers().invoke(call, models.ListSequenceSubscribersInputSchema.parse(scenario.input));
  if (scenario.operation === 'addSubscriberToSequence') return productionMutation(client.addSubscriberToSequence(), call, models.AddSubscriberToSequenceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listTagSubscribers') return client.listTagSubscribers().invoke(call, models.ListTagSubscribersInputSchema.parse(scenario.input));
  throw new Error(`unknown Kit operation ${scenario.operation}`);
}
