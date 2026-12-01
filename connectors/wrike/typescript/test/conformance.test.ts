// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { WrikeClient } from '../src/client.js';
import { CreateTaskInputSchema, DeleteTaskInputSchema, GetTaskInputSchema, ListTasksInputSchema, UpdateTaskInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/wrike/scenarios.json', import.meta.url));
const connection = { provider: 'wrike', name: 'wrike' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeWrike, '/api'));

async function invokeWrike(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiToken: SecretString }]> = [[connection, { apiToken: new SecretString('sample-wrike-api-token') }]];
  const client = new WrikeClient({ baseUrl: 'http://127.0.0.1:12345/api' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'wrike', context, {
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  }) as Call;
  const mutation = <Input, Output>(operation: Mutation<Input, Output>, input: Input) =>
    invokeProductionMutation(operation, scenario.idempotencyKey!, recording =>
      runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
  switch (scenario.operation) {
    case 'getTask': return client.getTask().invoke(call, GetTaskInputSchema.parse(scenario.input));
    case 'listTasks': return client.listTasks().invoke(call, ListTasksInputSchema.parse(scenario.input));
    case 'createTask': return mutation(client.createTask(), CreateTaskInputSchema.parse(scenario.input));
    case 'updateTask': return mutation(client.updateTask(), UpdateTaskInputSchema.parse(scenario.input));
    case 'deleteTask': return mutation(client.deleteTask(), DeleteTaskInputSchema.parse(scenario.input));
    default: throw new Error(`unknown Wrike operation ${scenario.operation}`);
  }
}
