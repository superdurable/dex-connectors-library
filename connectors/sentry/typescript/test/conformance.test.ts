// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation, type MutationAttempt } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { SentryClient } from '../src/client.js';
import * as models from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/sentry/scenarios.json', import.meta.url), { exactIntegerInputs: operation => operation === 'updateProject' });
const connection = { provider: 'sentry', name: 'sentry-issue-review' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeSentry));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation<Input, MutationAttempt<Output>, Call>(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeSentry(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const sender = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new SentryClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => {
      return { apiKey: new SecretString(scenario.name === 'listOrganizations-invalid-credentials' ? ' ' : 'test-secret-token') };
    },
  }, { send: sender });
  const call = scenarioCall(scenario, connection, 'sentry', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'listIssues') return client.listIssues().invoke(call, models.ListIssuesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getIssue') return client.getIssue().invoke(call, models.GetIssueInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateIssueStatus') return productionMutation(client.updateIssueStatus(), call, models.UpdateIssueStatusInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createTeam') return productionMutation(client.createTeam(), call, models.CreateTeamInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getTeam') return client.getTeam().invoke(call, models.GetTeamInputSchema.parse(scenario.input));
  if (scenario.operation === 'listTeams') return client.listTeams().invoke(call, models.ListTeamsInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateTeam') return productionMutation(client.updateTeam(), call, models.UpdateTeamInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteTeam') return productionMutation(client.deleteTeam(), call, models.DeleteTeamInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createRelease') return productionMutation(client.createRelease(), call, models.CreateReleaseInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getRelease') return client.getRelease().invoke(call, models.GetReleaseInputSchema.parse(scenario.input));
  if (scenario.operation === 'listReleases') return client.listReleases().invoke(call, models.ListReleasesInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateRelease') return productionMutation(client.updateRelease(), call, models.UpdateReleaseInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteRelease') return productionMutation(client.deleteRelease(), call, models.DeleteReleaseInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createProject') return productionMutation(client.createProject(), call, models.CreateProjectInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'assignIssue') return productionMutation(client.assignIssue(), call, models.AssignIssueInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteIssue') return productionMutation(client.deleteIssue(), call, models.DeleteIssueInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'renameProject') return productionMutation(client.renameProject(), call, models.RenameProjectInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteProject') return productionMutation(client.deleteProject(), call, models.DeleteProjectInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listIssueEvents') return client.listIssueEvents().invoke(call, models.ListIssueEventsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getIssueEvent') return client.getIssueEvent().invoke(call, models.GetIssueEventInputSchema.parse(scenario.input));
  if (scenario.operation === 'listProjects') return client.listProjects().invoke(call, models.ListProjectsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getProject') return client.getProject().invoke(call, models.GetProjectInputSchema.parse(scenario.input));
  if (scenario.operation === 'listOrganizations') return client.listOrganizations().invoke(call, models.ListOrganizationsInputSchema.parse(scenario.input));
  if (scenario.operation === 'createOrganization') return productionMutation(client.createOrganization(), call, models.CreateOrganizationInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getOrganization') return client.getOrganization().invoke(call, models.GetOrganizationInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateOrganization') return productionMutation(client.updateOrganization(), call, models.UpdateOrganizationInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateIssue') return productionMutation(client.updateIssue(), call, models.UpdateIssueInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateProject') return productionMutation(client.updateProject(), call, models.UpdateProjectInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listProjectEvents') return client.listProjectEvents().invoke(call, models.ListProjectEventsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getProjectEvent') return client.getProjectEvent().invoke(call, models.GetProjectEventInputSchema.parse(scenario.input));
  throw new Error(`unknown Sentry operation ${scenario.operation}`);
}
