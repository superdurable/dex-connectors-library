// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { Client } from '../src/index.js';
import { ExchangeRecorder, loadScenarios, replay, withScenarioHTTPServer, scenarioCall, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

import * as harvest from '../src/index.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/harvest/scenarios.json', import.meta.url), {exactIntegerInputs:true})
  .filter(scenario => /^(list|get)/.test(scenario.operation));
const connection = { provider: 'harvest', name: 'harvest' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeHarvest));

async function invokeHarvest(scenario: Scenario, recorder: ExchangeRecorder) {
  return withScenarioHTTPServer(recorder, async baseUrl => {
    const client = new Client({ baseUrl, accountId: '123' }, new StaticCredentialProvider([[connection, { apiKey: new SecretString(scenario.name.endsWith('-invalid-token') ? '' : 'test-secret-key') }]]));
    const call = scenarioCall(scenario, connection, 'harvest', {
      flowId: 'harvest-conformance', cancellationSignal: new AbortController().signal,
    }, { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
    switch (scenario.operation) {
      case 'listProjects': return client.listProjects().invoke(call, harvest.ListProjectsInputSchema.parse(scenario.input));
      case 'listTimeEntries': return client.listTimeEntries().invoke(call, harvest.ListTimeEntriesInputSchema.parse(scenario.input));
      case 'listClients': return client.listClients().invoke(call, harvest.ListClientsInputSchema.parse(scenario.input));
      case 'getClient': return client.getClient().invoke(call, harvest.GetClientInputSchema.parse(scenario.input));
      case 'getProject': return client.getProject().invoke(call, harvest.GetProjectInputSchema.parse(scenario.input));
      case 'getTimeEntry': return client.getTimeEntry().invoke(call, harvest.GetTimeEntryInputSchema.parse(scenario.input));
      case 'listUsers': return client.listUsers().invoke(call, harvest.ListUsersInputSchema.parse(scenario.input));
      case 'getUser': return client.getUser().invoke(call, harvest.GetUserInputSchema.parse(scenario.input));
      case 'getCurrentUser': return client.getCurrentUser().invoke(call, harvest.GetCurrentUserInputSchema.parse(scenario.input));
      case 'listContacts': return client.listContacts().invoke(call, harvest.ListContactsInputSchema.parse(scenario.input));
      case 'getContact': return client.getContact().invoke(call, harvest.GetContactInputSchema.parse(scenario.input));
      case 'getCompany': return client.getCompany().invoke(call, harvest.GetCompanyInputSchema.parse(scenario.input));
      case 'listTasks': return client.listTasks().invoke(call, harvest.ListTasksInputSchema.parse(scenario.input));
      case 'getTask': return client.getTask().invoke(call, harvest.GetTaskInputSchema.parse(scenario.input));
      case 'listInvoices': return client.listInvoices().invoke(call, harvest.ListInvoicesInputSchema.parse(scenario.input));
      case 'getInvoice': return client.getInvoice().invoke(call, harvest.GetInvoiceInputSchema.parse(scenario.input));
      case 'listExpenses': return client.listExpenses().invoke(call, harvest.ListExpensesInputSchema.parse(scenario.input));
      case 'getExpense': return client.getExpense().invoke(call, harvest.GetExpenseInputSchema.parse(scenario.input));
      case 'listEstimates': return client.listEstimates().invoke(call, harvest.ListEstimatesInputSchema.parse(scenario.input));
      case 'getEstimate': return client.getEstimate().invoke(call, harvest.GetEstimateInputSchema.parse(scenario.input));
    }
    throw new TypeError(`unknown Harvest operation ${scenario.operation}`);
  });
}
