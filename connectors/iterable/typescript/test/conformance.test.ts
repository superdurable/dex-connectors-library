// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { IterableClient } from '../src/client.js';
import { GetUserInputSchema, GetUserByIDInputSchema, TrackEventInputSchema, SubscribeUserToListInputSchema, UnsubscribeUserFromListInputSchema, UpsertUserInputSchema, DeleteUserInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/iterable/scenarios.json', import.meta.url));
const connection = { provider: 'iterable', name: 'iterable' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeIterable, '/api'));

async function invokeIterable(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = [[connection, { apiKey: new SecretString('sample-iterable-api-key') }]];
  const client = new IterableClient({ baseUrl: 'http://127.0.0.1:12345/api' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'iterable', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  switch (scenario.operation) {
    case 'getUser': return client.getUser().invoke(call, GetUserInputSchema.parse(scenario.input));
    case 'getUserByID': return client.getUserByID().invoke(call, GetUserByIDInputSchema.parse(scenario.input));
    case 'trackEvent': return mutation(client.trackEvent(), call, TrackEventInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'subscribeUserToList': return mutation(client.subscribeUserToList(), call, SubscribeUserToListInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'unsubscribeUserFromList': return mutation(client.unsubscribeUserFromList(), call, UnsubscribeUserFromListInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'upsertUser': return mutation(client.upsertUser(), call, UpsertUserInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'deleteUser': return mutation(client.deleteUser(), call, DeleteUserInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    default: throw new Error(`unknown Iterable operation ${scenario.operation}`);
  }
}

function mutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
