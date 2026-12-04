// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { GitLabClient } from '../src/client.js';
import { CreateIssueCommentInputSchema, CreateIssueInputSchema, CreateReleaseInputSchema, EditIssueInputSchema, GetIssueInputSchema, GetReleaseInputSchema, ListReleasesInputSchema, ListRepositoryTreeInputSchema, ListUserProjectsInputSchema, UpdateReleaseInputSchema, GetProjectInputSchema, ListIssuesInputSchema, UpdateIssueLabelsInputSchema, type UpdateIssueLabelsInput } from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/gitlab/scenarios.json', import.meta.url), { exactIntegerInputs: true });
const connection = { provider: 'gitlab', name: 'gitlab' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeGitLab));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeGitLab(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const sender = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new GitLabClient({ baseUrl: 'http://127.0.0.1' }, {
    resolve: async () => ({ accessToken: new SecretString('test-accesstoken') }),
  }, { send: sender });
  const call = scenarioCall(scenario, connection, 'gitlab', context, { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'getProject') return client.getProject().invoke(call, GetProjectInputSchema.parse(scenario.input));
  if (scenario.operation === 'listIssues') return client.listIssues().invoke(call, ListIssuesInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateIssueLabels') return productionMutation(client.updateIssueLabels(), call, UpdateIssueLabelsInputSchema.parse(scenario.input) as UpdateIssueLabelsInput, scenario.idempotencyKey!);
  if (scenario.operation === 'createIssue') return productionMutation(client.createIssue(), call, CreateIssueInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createIssueComment') return productionMutation(client.createIssueComment(), call, CreateIssueCommentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getIssue') return client.getIssue().invoke(call, GetIssueInputSchema.parse(scenario.input));
  if (scenario.operation === 'editIssue') return productionMutation(client.editIssue(), call, EditIssueInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'lockIssue') return productionMutation(client.lockIssue(), call, GetIssueInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteIssue') return productionMutation(client.deleteIssue(), call, GetIssueInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createRelease') return productionMutation(client.createRelease(), call, CreateReleaseInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getRelease') return client.getRelease().invoke(call, GetReleaseInputSchema.parse(scenario.input));
  if (scenario.operation === 'listReleases') return client.listReleases().invoke(call, ListReleasesInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateRelease') return productionMutation(client.updateRelease(), call, UpdateReleaseInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteRelease') return productionMutation(client.deleteRelease(), call, GetReleaseInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listRepositoryTree') return client.listRepositoryTree().invoke(call, ListRepositoryTreeInputSchema.parse(scenario.input));
  if (scenario.operation === 'listUserProjects') return client.listUserProjects().invoke(call, ListUserProjectsInputSchema.parse(scenario.input));
  throw new Error(`unknown GitLab operation ${scenario.operation}`);
}
