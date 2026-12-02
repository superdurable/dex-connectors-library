// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { AshbyClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, loadScenarios, replay, type ExchangeRecorder, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/ashby/scenarios.json', import.meta.url))
  .filter(scenario => /^(get|list|search)/.test(scenario.operation));
const connection = { provider: 'ashby', name: 'ashby' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeAshby, '/api'));

async function invokeAshby(scenario: Scenario, recorder: ExchangeRecorder) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = [[connection, { apiKey: new SecretString('sample-ashby-api-key') }]];
  const client = new AshbyClient({ baseUrl: 'http://127.0.0.1:12345/api' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call: Call = {
    context: { flowId: 'ashby-conformance', cancellationSignal: new AbortController().signal } as Call['context'],
    id: scenario.callId, connection, operation: { connectorId: 'ashby', operationId: scenario.operation },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
  if (scenario.operation === 'getCandidate') return client.getCandidate().invoke(call, models.GetCandidateInputSchema.parse(scenario.input));
  if (scenario.operation === 'listApplicationFeedback') return client.listApplicationFeedback().invoke(call, models.ListApplicationFeedbackInputSchema.parse(scenario.input));
  if (scenario.operation === 'listInterviews') return client.listInterviews().invoke(call, models.ListInterviewsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getInterview') return client.getInterview().invoke(call, models.GetInterviewInputSchema.parse(scenario.input));
  if (scenario.operation === 'listInterviewSchedules') return client.listInterviewSchedules().invoke(call, models.ListInterviewSchedulesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getInterviewSchedule') return client.getInterviewSchedule().invoke(call, models.GetInterviewScheduleInputSchema.parse(scenario.input));
  if (scenario.operation === 'listApplications') return client.listApplications().invoke(call, models.ListApplicationsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getApplication') return client.getApplication().invoke(call, models.GetApplicationInputSchema.parse(scenario.input));
  if (scenario.operation === 'listJobs') return client.listJobs().invoke(call, models.ListJobsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getJob') return client.getJob().invoke(call, models.GetJobInputSchema.parse(scenario.input));
  if (scenario.operation === 'searchJobs') return client.searchJobs().invoke(call, models.SearchJobsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listCandidateNotes') return client.listCandidateNotes().invoke(call, models.ListCandidateNotesInputSchema.parse(scenario.input));
  if (scenario.operation === 'listCandidateProjects') return client.listCandidateProjects().invoke(call, models.ListCandidateProjectsInputSchema.parse(scenario.input));
  if (scenario.operation === 'searchCandidates') return client.searchCandidates().invoke(call, models.SearchCandidatesInputSchema.parse(scenario.input));
  if (scenario.operation === 'listCandidates') return client.listCandidates().invoke(call, models.ListCandidatesInputSchema.parse(scenario.input));
  throw new Error(`unknown Ashby operation ${scenario.operation}`);
}
