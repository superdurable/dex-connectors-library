// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, type Mutation, SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { RabbitMQClient } from '../src/client.js';
import { GetQueueMetricsInputSchema, PublishMessageInputSchema, type PublishMessageInput, type PublishedMessage } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, scenarioCall, type HeartbeatContext, loadScenarios, replay, type ExchangeRecorder, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/rabbitmq/scenarios.json', import.meta.url));
const connection = { provider: 'rabbitmq', name: 'rabbitmq' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeRabbitMQ, ''));

async function invokeRabbitMQ(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { username: string; password: SecretString }]> = [[connection, { username: 'observer', password: new SecretString('sample-password') }]];
  const client = new RabbitMQClient({ managementUrl: 'http://127.0.0.1:12345' }, new StaticCredentialProvider(scenario.name.endsWith('-credentials-unavailable') ? [] : credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'rabbitmq', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'publishMessage') {
    const input = PublishMessageInputSchema.parse(scenario.input);
    return invokeProductionMutation(client.publishMessage(), scenario.idempotencyKey!,
      recording => runMutation(recording as Mutation<PublishMessageInput, PublishedMessage>, call, input), error => error instanceof RetryError);
  }
  if (scenario.operation === 'getQueueMetrics') return client.getQueueMetrics().invoke(call, GetQueueMetricsInputSchema.parse(scenario.input));
  throw new Error(`unknown RabbitMQ operation ${scenario.operation}`);
}
