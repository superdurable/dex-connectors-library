// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { NimbleClient } from '../src/client.js';
import { GetContactInputSchema, ListContactIDsInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

import {
  SearchContactIDsInputSchema,
  CreateContactInputSchema,
  UpdateContactInputSchema,
  DeleteContactInputSchema,
  ListContactNotesInputSchema,
  GetContactNoteInputSchema,
  CreateContactNoteInputSchema,
  UpdateContactNoteInputSchema,
  DeleteContactNoteInputSchema,
} from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/nimble/scenarios.json', import.meta.url));
const connection = { provider: 'nimble', name: 'nimble' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeNimble, '/api/v1'));

async function invokeNimble(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = scenario.name === 'listContactIDs-defect' ? [] : [[connection, { apiKey: new SecretString('test-token') }]];
  const client = new NimbleClient({ baseUrl: 'http://127.0.0.1:12345/api/v1' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'nimble', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'listContactIDs') return client.listContactIDs().invoke(call, ListContactIDsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getContact') return client.getContact().invoke(call, GetContactInputSchema.parse(scenario.input));
  if (scenario.operation === 'searchContactIDs') return client.searchContactIDs().invoke(call, SearchContactIDsInputSchema.parse(scenario.input));
  if (scenario.operation === 'createContact') return productionMutation(client.createContact(), call, CreateContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateContact') return productionMutation(client.updateContact(), call, UpdateContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteContact') return productionMutation(client.deleteContact(), call, DeleteContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listContactNotes') return client.listContactNotes().invoke(call, ListContactNotesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getContactNote') return client.getContactNote().invoke(call, GetContactNoteInputSchema.parse(scenario.input));
  if (scenario.operation === 'createContactNote') return productionMutation(client.createContactNote(), call, CreateContactNoteInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateContactNote') return productionMutation(client.updateContactNote(), call, UpdateContactNoteInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteContactNote') return productionMutation(client.deleteContactNote(), call, DeleteContactNoteInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Nimble operation ${scenario.operation}`);
}

function productionMutation<Input, Output>(mutation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(mutation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}
