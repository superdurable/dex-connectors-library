// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { AshbyClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/ashby/scenarios.json', import.meta.url));
const connection = { provider: 'ashby', name: 'ashby' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeAshby, '/api'));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeAshby(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = [[connection, { apiKey: new SecretString('sample-ashby-api-key') }]];
  const client = new AshbyClient({ baseUrl: 'http://127.0.0.1:12345/api' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'ashby', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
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
  if (scenario.operation === 'submitApplicationFeedback') return productionMutation(client.submitApplicationFeedback(), call, models.SubmitApplicationFeedbackInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'cancelInterviewSchedule') return productionMutation(client.cancelInterviewSchedule(), call, models.CancelInterviewScheduleInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'cancelInterviewEvent') return productionMutation(client.cancelInterviewEvent(), call, models.CancelInterviewEventInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'transferApplication') return productionMutation(client.transferApplication(), call, models.TransferApplicationInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'setApplicationSource') return productionMutation(client.setApplicationSource(), call, models.SetApplicationSourceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteApplication') return productionMutation(client.deleteApplication(), call, models.DeleteApplicationInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateJobTitle') return productionMutation(client.updateJobTitle(), call, models.UpdateJobTitleInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'setJobStatus') return productionMutation(client.setJobStatus(), call, models.SetJobStatusInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'addCandidateProject') return productionMutation(client.addCandidateProject(), call, models.CandidateProjectInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'removeCandidateProject') return productionMutation(client.removeCandidateProject(), call, models.CandidateProjectInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'addCandidateTag') return productionMutation(client.addCandidateTag(), call, models.CandidateTagInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'removeCandidateTag') return productionMutation(client.removeCandidateTag(), call, models.CandidateTagInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateCandidate') return productionMutation(client.updateCandidate(), call, models.UpdateCandidateInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'requestApplicationFeedback') return productionMutation(client.requestApplicationFeedback(), call, models.RequestApplicationFeedbackInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createInterviewSchedule') return productionMutation(client.createInterviewSchedule(), call, models.CreateInterviewScheduleInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createApplication') return productionMutation(client.createApplication(), call, models.CreateApplicationInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'changeApplicationStage') return productionMutation(client.changeApplicationStage(), call, models.ChangeApplicationStageInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createJob') return productionMutation(client.createJob(), call, models.CreateJobInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createCandidateNote') return productionMutation(client.createCandidateNote(), call, models.CreateCandidateNoteInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createCandidate') return productionMutation(client.createCandidate(), call, models.CreateCandidateInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Ashby operation ${scenario.operation}`);
}
