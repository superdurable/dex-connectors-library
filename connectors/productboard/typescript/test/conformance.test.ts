// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { ProductboardClient } from '../src/client.js';
import { ListFeaturesInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

import {
  ArchiveNoteInputSchema,
  CreateFeatureInputSchema,
  CreateTextNoteInputSchema,
  DeleteFeatureInputSchema,
  DeleteNoteInputSchema,
  GetFeatureInputSchema,
  GetNoteInputSchema,
  ListNotesInputSchema,
  RenameFeatureInputSchema,
  RenameNoteInputSchema,
} from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/productboard/scenarios.json', import.meta.url));
const connection = { provider: 'productboard', name: 'productboard' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeProductboard, '/v2'));

async function invokeProductboard(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiToken: SecretString }]> = scenario.name.endsWith('-credentials-unavailable') ? [] : [[connection, { apiToken: new SecretString('sample-productboard-token') }]];
  const client = new ProductboardClient({ baseUrl: 'http://127.0.0.1:12345/v2' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'productboard', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'listFeatures') return client.listFeatures().invoke(call, ListFeaturesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getFeature') return client.getFeature().invoke(call, GetFeatureInputSchema.parse(scenario.input));
  if (scenario.operation === 'createFeature') return productionMutation(client.createFeature(), call, CreateFeatureInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'renameFeature') return productionMutation(client.renameFeature(), call, RenameFeatureInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteFeature') return productionMutation(client.deleteFeature(), call, DeleteFeatureInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listNotes') return client.listNotes().invoke(call, ListNotesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getNote') return client.getNote().invoke(call, GetNoteInputSchema.parse(scenario.input));
  if (scenario.operation === 'createTextNote') return productionMutation(client.createTextNote(), call, CreateTextNoteInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'renameNote') return productionMutation(client.renameNote(), call, RenameNoteInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'archiveNote') return productionMutation(client.archiveNote(), call, ArchiveNoteInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteNote') return productionMutation(client.deleteNote(), call, DeleteNoteInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Productboard operation ${scenario.operation}`);
}

function productionMutation<Input, Output>(mutation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(mutation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}
