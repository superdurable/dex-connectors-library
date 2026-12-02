// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { LeverClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, loadScenarios, replay, type ExchangeRecorder, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/lever/scenarios.json', import.meta.url))
  .filter(scenario => new Set(['listOpportunities', 'getPosting', 'listPostings', 'getNote', 'listNotes', 'getInterview', 'listInterviews', 'getUser', 'listUsers', 'getOpportunity']).has(scenario.operation));
const connection = { provider: 'lever', name: 'lever' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeLever, '/api'));

async function invokeLever(scenario: Scenario, recorder: ExchangeRecorder) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = [[connection, { apiKey: new SecretString('sample-lever-api-key') }]];
  const client = new LeverClient({ baseUrl: 'http://127.0.0.1:12345/api' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call: Call = {
    context: { flowId: 'lever-conformance', cancellationSignal: new AbortController().signal } as Call['context'],
    id: scenario.callId, connection, operation: { connectorId: 'lever', operationId: scenario.operation },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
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
  throw new Error(`unknown Lever operation ${scenario.operation}`);
}
