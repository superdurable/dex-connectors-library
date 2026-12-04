// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { FacebookPagesClient } from '../src/client.js';
import { DeletePostInputSchema, GetPostInputSchema, ListPostsInputSchema, PublishTextPostInputSchema, UpdatePostInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/meta/facebook-pages/scenarios.json', import.meta.url));
const connection = { provider: 'facebook-pages', name: 'facebook-pages' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeFacebookPages, '/v25.0'));

async function invokeFacebookPages(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { pageAccessToken: SecretString }]> = [[connection, { pageAccessToken: new SecretString('test-page-token') }]];
  const client = new FacebookPagesClient({ baseUrl: 'http://127.0.0.1:12345/v25.0' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call: Call = {
    context: { flowId: 'facebook-pages-conformance', cancellationSignal: new AbortController().signal } as Call['context'],
    id: scenario.callId, connection, operation: { connectorId: 'facebook-pages', operationId: scenario.operation },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
  if (scenario.operation === 'listPosts') return client.listPosts().invoke(call, ListPostsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getPost') return client.getPost().invoke(call, GetPostInputSchema.parse(scenario.input));
  const mutationCall = scenarioCall(scenario, connection, 'facebook-pages', context) as Call;
  if (scenario.operation === 'publishTextPost') {
    return replayMutation(client.publishTextPost(), mutationCall, PublishTextPostInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  }
  if (scenario.operation === 'updatePost') {
    return replayMutation(client.updatePost(), mutationCall, UpdatePostInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  }
  if (scenario.operation === 'deletePost') {
    return replayMutation(client.deletePost(), mutationCall, DeletePostInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  }
  throw new Error(`unknown Facebook Pages operation ${scenario.operation}`);
}

function replayMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}
