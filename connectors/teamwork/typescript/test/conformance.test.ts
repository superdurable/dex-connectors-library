// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { TeamworkClient } from '../src/client.js';
import { GetTaskInputSchema, ListTasksInputSchema, CreateTaskInputSchema, UpdateTaskInputSchema, DeleteTaskInputSchema, ListProjectsInputSchema, GetProjectInputSchema, CreateProjectInputSchema, UpdateProjectInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, type HeartbeatContext, type ExchangeRecorder, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/teamwork/scenarios.json', import.meta.url));
const connection = { provider: 'teamwork', name: 'teamwork' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeTeamwork, '/api'));

async function invokeTeamwork(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiToken: SecretString }]> = [[connection, { apiToken: new SecretString('sample-teamwork-api-token') }]];
  const client = new TeamworkClient({ baseUrl: 'http://127.0.0.1:12345/api' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call: Call = {
    context: context as unknown as Call['context'],
    id: scenario.callId, connection, operation: { connectorId: 'teamwork', operationId: scenario.operation },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
  if (scenario.operation === 'getTask') return client.getTask().invoke(call, GetTaskInputSchema.parse(scenario.input));
  if (scenario.operation === 'listTasks') return client.listTasks().invoke(call, ListTasksInputSchema.parse(scenario.input));
  if (scenario.operation === 'createTask') return mutation(client.createTask(), call, CreateTaskInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateTask') return mutation(client.updateTask(), call, UpdateTaskInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteTask') return mutation(client.deleteTask(), call, DeleteTaskInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listProjects') return client.listProjects().invoke(call, ListProjectsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getProject') return client.getProject().invoke(call, GetProjectInputSchema.parse(scenario.input));
  if (scenario.operation === 'createProject') return mutation(client.createProject(), call, CreateProjectInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateProject') return mutation(client.updateProject(), call, UpdateProjectInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Teamwork operation ${scenario.operation}`);
}

function mutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
