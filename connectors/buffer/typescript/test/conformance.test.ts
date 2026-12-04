// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { BufferClient } from '../src/client.js';
import { GetChannelInputSchema, CreateIdeaInputSchema, ListIdeasInputSchema, ListOrganizationsInputSchema, ListChannelsInputSchema, GetPostInputSchema, ListPostsInputSchema, CreatePostInputSchema, CreateScheduledPostInputSchema, PublishPostNowInputSchema, EditPostInputSchema, DeletePostInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/buffer/scenarios.json', import.meta.url), { exactIntegerInputs: true });
const connection = { provider: 'buffer', name: 'buffer' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeBuffer, ''));

async function invokeBuffer(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = [[connection, { apiKey: new SecretString('sample-api-key') }]];
  const client = new BufferClient({ baseUrl: 'http://127.0.0.1:12345' }, new StaticCredentialProvider(scenario.name === 'listOrganizations-credentials-unavailable' ? [] : credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'buffer', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'getChannel') return client.getChannel().invoke(call, GetChannelInputSchema.parse(scenario.input));
  if (scenario.operation === 'deletePost') return productionMutation(client.deletePost(), call, DeletePostInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'editPost') return productionMutation(client.editPost(), call, EditPostInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'publishPostNow') return productionMutation(client.publishPostNow(), call, PublishPostNowInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createScheduledPost') return productionMutation(client.createScheduledPost(), call, CreateScheduledPostInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createPost') return productionMutation(client.createPost(), call, CreatePostInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listPosts') return client.listPosts().invoke(call, ListPostsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getPost') return client.getPost().invoke(call, GetPostInputSchema.parse(scenario.input));
  if (scenario.operation === 'listChannels') return client.listChannels().invoke(call, ListChannelsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listOrganizations') return client.listOrganizations().invoke(call, ListOrganizationsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listIdeas') return client.listIdeas().invoke(call, ListIdeasInputSchema.parse(scenario.input));
  if (scenario.operation === 'createIdea') return productionMutation(client.createIdea(), call, CreateIdeaInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Buffer operation ${scenario.operation}`);
}

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
