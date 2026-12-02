// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { UpstashRedisClient } from '../src/client.js';
import { GetKeyInputSchema, SetKeyInputSchema, DeleteKeyInputSchema, ListKeysInputSchema, GetListLengthInputSchema, GetInfoInputSchema, PushListItemInputSchema, PublishMessageInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, type HeartbeatContext, type ExchangeRecorder, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/upstash/redis/scenarios.json', import.meta.url));
const connection = { provider: 'upstash-redis', name: 'upstash-redis' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeUpstashRedis, ''));

async function invokeUpstashRedis(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { restToken: SecretString }]> = [[connection, { restToken: new SecretString(scenario.name === 'getInfo-defect' ? '' : 'sample-redis-token') }]];
  const client = new UpstashRedisClient({ baseUrl: 'http://127.0.0.1:12345' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call: Call = {
    context: context as unknown as Call['context'],
    id: scenario.callId, connection, operation: { connectorId: 'upstash-redis', operationId: scenario.operation },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
  if (scenario.operation === 'getKey') return client.getKey().invoke(call, GetKeyInputSchema.parse(scenario.input));
  if (scenario.operation === 'setKey') return mutation(client.setKey(), call, SetKeyInputSchema.parse({ expireAtUnixSeconds: 0, ...scenario.input }), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteKey') return mutation(client.deleteKey(), call, DeleteKeyInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listKeys') return client.listKeys().invoke(call, ListKeysInputSchema.parse(scenario.input));
  if (scenario.operation === 'getListLength') return client.getListLength().invoke(call, GetListLengthInputSchema.parse(scenario.input));
  if (scenario.operation === 'getInfo') return client.getInfo().invoke(call, GetInfoInputSchema.parse(scenario.input));
  if (scenario.operation === 'pushListItem') return mutation(client.pushListItem(), call, PushListItemInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'publishMessage') return mutation(client.publishMessage(), call, PublishMessageInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Upstash Redis operation ${scenario.operation}`);
}

function mutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
