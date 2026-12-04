// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { InsightlyClient } from '../src/client.js';
import { GetContactInputSchema, ListContactsInputSchema, ListRecordsInputSchema, GetRecordInputSchema, SearchRecordsInputSchema, CreateRecordInputSchema, UpdateRecordInputSchema, DeleteRecordInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/insightly/scenarios.json', import.meta.url));
const connection = { provider: 'insightly', name: 'insightly' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeInsightly, '/v3.1'));

async function invokeInsightly(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = scenario.name === 'listContacts-defect' ? [] : [[connection, { apiKey: new SecretString('test-token') }]];
  const client = new InsightlyClient({ baseUrl: 'http://127.0.0.1:12345/v3.1' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'insightly', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  switch (scenario.operation) {
    case 'listContacts': return client.listContacts().invoke(call, ListContactsInputSchema.parse(scenario.input));
    case 'getContact': return client.getContact().invoke(call, GetContactInputSchema.parse(scenario.input));
    case 'listRecords': return client.listRecords().invoke(call, ListRecordsInputSchema.parse(scenario.input));
    case 'getRecord': return client.getRecord().invoke(call, GetRecordInputSchema.parse(scenario.input));
    case 'searchRecords': return client.searchRecords().invoke(call, SearchRecordsInputSchema.parse(scenario.input));
    case 'createRecord': return mutation(client.createRecord(), call, CreateRecordInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'updateRecord': return mutation(client.updateRecord(), call, UpdateRecordInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'deleteRecord': return mutation(client.deleteRecord(), call, DeleteRecordInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    default: throw new Error(`unknown Insightly operation ${scenario.operation}`);
  }
}

function mutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
