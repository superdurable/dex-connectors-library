// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { GetResponseClient } from '../src/client.js';
import { CreateContactInputSchema, DeleteContactInputSchema, GetContactInputSchema, ListContactsInputSchema, UpdateContactInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/getresponse/scenarios.json', import.meta.url));
const connection = { provider: 'getresponse', name: 'getresponse' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeGetResponse, '/v3'));

async function invokeGetResponse(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const client = new GetResponseClient({ baseUrl: 'http://127.0.0.1:12345/v3' }, new StaticCredentialProvider([[connection, { apiKey: new SecretString('test-token') }]]), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'getresponse', context) as Call;
  if (scenario.operation === 'listContacts') return client.listContacts().invoke(call, ListContactsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getContact') return client.getContact().invoke(call, GetContactInputSchema.parse(scenario.input));
  if (scenario.operation === 'createContact') return productionMutation(client.createContact(), call, CreateContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateContact') return productionMutation(client.updateContact(), call, UpdateContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteContact') return productionMutation(client.deleteContact(), call, DeleteContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown GetResponse operation ${scenario.operation}`);
}

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}
