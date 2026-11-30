// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { RetryError, runMutation, type Mutation, SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { BasecampClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, scenarioCall, HeartbeatContext, invokeProductionMutation, loadScenarios, replay, type ExchangeRecorder, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const metadata = JSON.parse(readFileSync(new URL('../dex-connector.json', import.meta.url), 'utf8')) as {factories: {operationId: string}[]};
const operations = new Set(metadata.factories.map(factory => factory.operationId));
const scenarios = loadScenarios(new URL('../../../../conformance/connectors/basecamp/scenarios.json', import.meta.url),{exactIntegerInputs: operation => operation === 'repositionTodo' || operation === 'repositionTodoList'}).filter(scenario => operations.has(scenario.operation));
const connection = { provider: 'basecamp', name: 'basecamp' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeBasecamp, ''));

async function invokeBasecamp(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials = {
    oauthClientId: 'synthetic-client-id', oauthClientSecret: new SecretString('synthetic-client-secret'),
    accessToken: new SecretString('test-basecamp-token'), refreshToken: new SecretString(scenario.name.endsWith('-credential-missing') ? '' : 'synthetic-refresh-token'),
  };
  const maxResponseBytes = (scenario.name.startsWith('listAccounts-oversized') || scenario.name.endsWith('-ack-too-large')) ? 16 : 1_048_576;
  const client = new BasecampClient({ baseUrl: 'http://127.0.0.1:12345', maxResponseBytes, apiBaseUrl: 'http://127.0.0.1:12345' }, new StaticCredentialProvider([[connection, credentials]]), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'basecamp', context, {
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  }) as Call;
  function checkMutation<I, O>(operation: Mutation<I,O>, input: I) {
    return invokeProductionMutation(operation,scenario.idempotencyKey!,
      recording => runMutation(recording as Mutation<I,O>,call,input),
      error => error instanceof RetryError);
  }
  switch (scenario.operation) {
    case 'archiveProject': return checkMutation(client.archiveProject(), models.GetProjectInputSchema.parse(scenario.input));
    case 'unarchiveProject': return checkMutation(client.unarchiveProject(), models.GetProjectInputSchema.parse(scenario.input));
    case 'trashProject': return checkMutation(client.trashProject(), models.GetProjectInputSchema.parse(scenario.input));
    case 'pinMessage': return checkMutation(client.pinMessage(), models.GetMessageInputSchema.parse(scenario.input));
    case 'unpinMessage': return checkMutation(client.unpinMessage(), models.GetMessageInputSchema.parse(scenario.input));
    case 'trashMessage': return checkMutation(client.trashMessage(), models.GetMessageInputSchema.parse(scenario.input));
    case 'completeTodo': return checkMutation(client.completeTodo(), models.GetTodoInputSchema.parse(scenario.input));
    case 'uncompleteTodo': return checkMutation(client.uncompleteTodo(), models.GetTodoInputSchema.parse(scenario.input));
    case 'trashTodo': return checkMutation(client.trashTodo(), models.GetTodoInputSchema.parse(scenario.input));
    case 'trashTodoList': return checkMutation(client.trashTodoList(), models.GetTodoListInputSchema.parse(scenario.input));
    case 'trashScheduleEntry': return checkMutation(client.trashScheduleEntry(), models.GetScheduleEntryInputSchema.parse(scenario.input));
    case 'repositionTodo': return checkMutation(client.repositionTodo(), models.RepositionTodoInputSchema.parse(scenario.input));
    case 'repositionTodoList': return checkMutation(client.repositionTodoList(), models.RepositionTodoListInputSchema.parse(scenario.input));
    case 'updateProject': return checkMutation(client.updateProject(), models.UpdateProjectInputSchema.parse(scenario.input));
    case 'updateTodoList': return checkMutation(client.updateTodoList(), models.UpdateTodoListInputSchema.parse(scenario.input));
    case 'updateMessage': return checkMutation(client.updateMessage(), models.UpdateMessageInputSchema.parse(scenario.input));
    case 'publishMessage': return checkMutation(client.publishMessage(), models.GetMessageInputSchema.parse(scenario.input));
    case 'grantProjectAccess': return checkMutation(client.grantProjectAccess(), models.ProjectPersonAccessInputSchema.parse(scenario.input));
    case 'revokeProjectAccess': return checkMutation(client.revokeProjectAccess(), models.ProjectPersonAccessInputSchema.parse(scenario.input));
    case 'updateTodo': return checkMutation(client.updateTodo(), models.UpdateTodoInputSchema.parse(scenario.input));
    case 'updateScheduleEntry': return checkMutation(client.updateScheduleEntry(), models.UpdateScheduleEntryInputSchema.parse(scenario.input));
    case 'createProject': return checkMutation(client.createProject(), models.CreateProjectInputSchema.parse(scenario.input));
    case 'createTodoList': return checkMutation(client.createTodoList(), models.CreateTodoListInputSchema.parse(scenario.input));
    case 'createTodo': return checkMutation(client.createTodo(), models.CreateTodoInputSchema.parse(scenario.input));
    case 'createMessage': return checkMutation(client.createMessage(), models.CreateMessageInputSchema.parse(scenario.input));
    case 'createScheduleEntry': return checkMutation(client.createScheduleEntry(), models.CreateScheduleEntryInputSchema.parse(scenario.input));
    case 'enrollPerson': return checkMutation(client.enrollPerson(), models.EnrollPersonInputSchema.parse(scenario.input));
    case 'listAccounts': return client.listAccounts().invoke(call, models.ListAccountsInputSchema.parse(scenario.input));
    case 'listProjects': return client.listProjects().invoke(call, models.ListProjectsInputSchema.parse(scenario.input));
    case 'getProject': return client.getProject().invoke(call, models.GetProjectInputSchema.parse(scenario.input));
    case 'listTodos': return client.listTodos().invoke(call, models.ListTodosInputSchema.parse(scenario.input));
    case 'getTodo': return client.getTodo().invoke(call, models.GetTodoInputSchema.parse(scenario.input));
    case 'listPeople': return client.listPeople().invoke(call, models.ListPeopleInputSchema.parse(scenario.input));
    case 'listProjectPeople': return client.listProjectPeople().invoke(call, models.ListProjectPeopleInputSchema.parse(scenario.input));
    case 'getPerson': return client.getPerson().invoke(call, models.GetPersonInputSchema.parse(scenario.input));
    case 'listTodoLists': return client.listTodoLists().invoke(call, models.ListTodoListsInputSchema.parse(scenario.input));
    case 'getTodoList': return client.getTodoList().invoke(call, models.GetTodoListInputSchema.parse(scenario.input));
    case 'listMessages': return client.listMessages().invoke(call, models.ListMessagesInputSchema.parse(scenario.input));
    case 'getMessage': return client.getMessage().invoke(call, models.GetMessageInputSchema.parse(scenario.input));
    case 'listScheduleEntries': return client.listScheduleEntries().invoke(call, models.ListScheduleEntriesInputSchema.parse(scenario.input));
    case 'getScheduleEntry': return client.getScheduleEntry().invoke(call, models.GetScheduleEntryInputSchema.parse(scenario.input));
  }
  throw new Error(`unknown Basecamp operation ${scenario.operation}`);
}

it.each([
  [201, 'TRANSPORT', 'claimed'],
  [429, 'RATE_LIMIT', 'canResend'],
  [503, 'AVAILABILITY', 'canResend'],
] as const)('keeps HTTP %i evidence when the creation body is interrupted', async (status, kind, state) => {
  const source = scenarios.find((scenario) => scenario.name === 'createProject-success')!;
  const context = new HeartbeatContext(undefined, undefined, source.name, source.callId, true);
  const call = scenarioCall(source, connection, 'basecamp', context, {
    reportProgress() {},
    writeText() {},
    hasProgressStream: () => false,
    hasTextStream: () => false,
  }) as Call;
  const client = new BasecampClient(
    { apiBaseUrl: 'http://127.0.0.1:12345' },
    new StaticCredentialProvider([
      [
        connection,
        {
          oauthClientId: 'client',
          oauthClientSecret: new SecretString('secret'),
          accessToken: new SecretString('test-token'),
          refreshToken: new SecretString('refresh'),
        },
      ],
    ]),
    {
      send: async () => {
        throw new ProviderTransportError(false, status, { 'retry-after': '2' });
      },
    },
  );
  const result = await client
    .createProject()
    .invoke(call, models.CreateProjectInputSchema.parse(source.input));
  expect(result).toMatchObject({ kind: 'retry', retryAfterMs: 2000, failure: { kind } });
  expect(context.marker).toMatchObject({ singleDispatchMarkers: { [source.callId]: { state } } });
});
