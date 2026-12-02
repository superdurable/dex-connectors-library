// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';
import { BitbucketClient } from '../src/client.js';
import * as models from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/atlassian/bitbucket/scenarios.json', import.meta.url), { exactIntegerInputs: true });
const connection = { provider: 'bitbucket', name: 'bitbucket' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeBitbucket));

async function invokeBitbucket(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const sender = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new BitbucketClient({ baseUrl: 'http://127.0.0.1:12345/2.0' }, {
    resolve: async () => ({ accessToken: new SecretString('test-token') }),
  }, { send: sender });
  const call = scenarioCall(scenario, connection, 'bitbucket', context) as Call;
  if (scenario.operation === 'listRepositories') return client.listRepositories().invoke(call, models.ListRepositoriesInputSchema.parse(scenario.input));
  if (scenario.operation === 'listPullRequests') return client.listPullRequests().invoke(call, models.ListPullRequestsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listBranches') return client.listBranches().invoke(call, models.ListBranchesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getBranch') return client.getBranch().invoke(call, models.BranchRefInputSchema.parse(scenario.input));
  if (scenario.operation === 'createBranch') return productionMutation(client.createBranch(), call, models.CreateBranchInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteBranch') return productionMutation(client.deleteBranch(), call, models.BranchRefInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listPullRequestComments') return client.listPullRequestComments().invoke(call, models.PullRequestActionInputSchema.parse(scenario.input));
  if (scenario.operation === 'getPullRequestComment') return client.getPullRequestComment().invoke(call, models.PullRequestCommentIDInputSchema.parse(scenario.input));
  if (scenario.operation === 'createPullRequestComment') return productionMutation(client.createPullRequestComment(), call, models.CreatePullRequestCommentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updatePullRequestComment') return productionMutation(client.updatePullRequestComment(), call, models.UpdatePullRequestCommentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deletePullRequestComment') return productionMutation(client.deletePullRequestComment(), call, models.PullRequestCommentIDInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'resolvePullRequestComment') return productionMutation(client.resolvePullRequestComment(), call, models.PullRequestCommentIDInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'unresolvePullRequestComment') return productionMutation(client.unresolvePullRequestComment(), call, models.PullRequestCommentIDInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createPullRequest') return productionMutation(client.createPullRequest(), call, models.CreatePullRequestInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'mergePullRequest') return productionMutation(client.mergePullRequest(), call, models.PullRequestActionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'declinePullRequest') return productionMutation(client.declinePullRequest(), call, models.PullRequestActionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createRepository') return productionMutation(client.createRepository(), call, models.CreateRepositoryInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateRepository') return productionMutation(client.updateRepository(), call, models.UpdateRepositoryInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteRepository') return productionMutation(client.deleteRepository(), call, models.DeleteRepositoryInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getRepository') return client.getRepository().invoke(call, models.GetRepositoryInputSchema.parse(scenario.input));
  if (scenario.operation === 'getPullRequest') return client.getPullRequest().invoke(call, models.GetPullRequestInputSchema.parse(scenario.input));
  if (scenario.operation === 'updatePullRequestTitle') return productionMutation(client.updatePullRequestTitle(), call, models.UpdatePullRequestTitleInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Bitbucket operation ${scenario.operation}`);
}

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}
