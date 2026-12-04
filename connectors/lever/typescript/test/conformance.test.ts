// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { LeverClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/lever/scenarios.json', import.meta.url),
  { exactIntegerInputs: operation => operation === 'updateInterview' || operation === 'createInterview' });
const connection = { provider: 'lever', name: 'lever' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeLever, '/api'));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeLever(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = [[connection, { apiKey: new SecretString('sample-lever-api-key') }]];
  const client = new LeverClient({ baseUrl: 'http://127.0.0.1:12345/api' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'lever', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'getOpportunity') return client.getOpportunity().invoke(call, models.GetOpportunityInputSchema.parse(scenario.input));
  if (scenario.operation === 'listOpportunities') return client.listOpportunities().invoke(call, models.ListOpportunitiesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getPosting') return client.getPosting().invoke(call, models.GetPostingInputSchema.parse(scenario.input));
  if (scenario.operation === 'listPostings') return client.listPostings().invoke(call, models.ListPostingsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getNote') return client.getNote().invoke(call, models.GetNoteInputSchema.parse(scenario.input));
  if (scenario.operation === 'listNotes') return client.listNotes().invoke(call, models.ListNotesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getInterview') return client.getInterview().invoke(call, models.GetInterviewInputSchema.parse(scenario.input));
  if (scenario.operation === 'listInterviews') return client.listInterviews().invoke(call, models.ListInterviewsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getUser') return client.getUser().invoke(call, models.GetUserInputSchema.parse(scenario.input));
  if (scenario.operation === 'listUsers') return client.listUsers().invoke(call, models.ListUsersInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateOpportunityStage') return productionMutation(client.updateOpportunityStage(), call, models.UpdateOpportunityStageInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'setOpportunityArchiveState') return productionMutation(client.setOpportunityArchiveState(), call, models.SetOpportunityArchiveStateInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updatePosting') return productionMutation(client.updatePosting(), call, models.UpdatePostingInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateNote') return productionMutation(client.updateNote(), call, models.UpdateNoteInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteNote') return productionMutation(client.deleteNote(), call, models.DeleteNoteInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateInterview') return productionMutation(client.updateInterview(), call, models.UpdateInterviewInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteInterview') return productionMutation(client.deleteInterview(), call, models.DeleteInterviewInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateUser') return productionMutation(client.updateUser(), call, models.UpdateUserInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deactivateUser') return productionMutation(client.deactivateUser(), call, models.SetUserActivationInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'reactivateUser') return productionMutation(client.reactivateUser(), call, models.SetUserActivationInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createOpportunity') return productionMutation(client.createOpportunity(), call, models.CreateOpportunityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createPosting') return productionMutation(client.createPosting(), call, models.CreatePostingInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createNote') return productionMutation(client.createNote(), call, models.CreateNoteInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createInterview') return productionMutation(client.createInterview(), call, models.CreateInterviewInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createUser') return productionMutation(client.createUser(), call, models.CreateUserInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Lever operation ${scenario.operation}`);
}
