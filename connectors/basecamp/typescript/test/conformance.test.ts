// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { BasecampClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, loadScenarios, replay, type ExchangeRecorder, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const metadata = JSON.parse(readFileSync(new URL('../dex-connector.json', import.meta.url), 'utf8')) as {factories: {operationId: string}[]};
const operations = new Set(metadata.factories.map(factory => factory.operationId));
const scenarios = loadScenarios(new URL('../../../../conformance/connectors/basecamp/scenarios.json', import.meta.url)).filter(scenario => operations.has(scenario.operation));
const connection = { provider: 'basecamp', name: 'basecamp' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeBasecamp, ''));

async function invokeBasecamp(scenario: Scenario, recorder: ExchangeRecorder) {
  const credentials = {
    oauthClientId: 'synthetic-client-id', oauthClientSecret: new SecretString('synthetic-client-secret'),
    accessToken: new SecretString('test-basecamp-token'), refreshToken: new SecretString('synthetic-refresh-token'),
  };
  const maxResponseBytes = scenario.name.startsWith('listAccounts-oversized') ? 16 : 1_048_576;
  const client = new BasecampClient({ baseUrl: 'http://127.0.0.1:12345', maxResponseBytes, apiBaseUrl: 'http://127.0.0.1:12345' }, new StaticCredentialProvider([[connection, credentials]]), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call: Call = {
    context: { flowId: 'basecamp-conformance', cancellationSignal: new AbortController().signal } as Call['context'],
    id: scenario.callId, connection, operation: { connectorId: 'basecamp', operationId: scenario.operation },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
  switch (scenario.operation) {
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
