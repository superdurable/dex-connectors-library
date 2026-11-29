// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import {
  SecretString,
  StaticCredentialProvider,
  RetryError,
  runMutation,
  type Mutation,
  type Call,
} from '@superdurable/connectors-sdk';
import { Client } from '../src/index.js';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import {
  answerRecordedRequest,
  invokeProductionMutation,
  type HeartbeatContext,
  ExchangeRecorder,
  loadScenarios,
  replay,
  withScenarioHTTPServer,
  scenarioCall,
  type Scenario,
} from '../../../../conformance/runners/typescript/connector_scenarios.js';

import * as harvest from '../src/index.js';

const scenarios = loadScenarios(
  new URL('../../../../conformance/connectors/harvest/scenarios.json', import.meta.url),
  { exactIntegerInputs: true },
);
const connection = { provider: 'harvest', name: 'harvest' };

it.each(scenarios)('matches Go conformance: $name', (scenario) => replay(scenario, invokeHarvest));

async function invokeHarvest(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  if (/^(create|delete|update|stop)/.test(scenario.operation)) {
    const sender = (request: ProviderRequest) =>
      answerRecordedRequest(recorder, request, (before) => new ProviderTransportError(before));
    return invoke('http://127.0.0.1:12345', sender);
  }
  return withScenarioHTTPServer(recorder, (baseUrl) => invoke(baseUrl));

  async function invoke(
    baseUrl: string,
    sender?: (request: ProviderRequest) => ReturnType<typeof answerRecordedRequest>,
  ) {
    const client = new Client(
      { baseUrl, accountId: '123', maxResponseBytes: scenario.name.endsWith('-byte-limit') ? 16 : 0 },
      new StaticCredentialProvider([
        [
          connection,
          { apiKey: new SecretString(scenario.name.endsWith('-invalid-token') ? '' : 'test-secret-key') },
        ],
      ]),
      sender,
    );
    const call = scenarioCall(scenario, connection, 'harvest', context, {
      reportProgress() {},
      writeText() {},
      hasProgressStream: () => false,
      hasTextStream: () => false,
    }) as Call;
    switch (scenario.operation) {
      case 'createClient':
        return verifyMutation(
          client.createClient(),
          call,
          harvest.CreateClientInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'createContact':
        return verifyMutation(
          client.createContact(),
          call,
          harvest.CreateContactInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'createEstimate':
        return verifyMutation(
          client.createEstimate(),
          call,
          harvest.CreateEstimateInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'createExpense':
        return verifyMutation(
          client.createExpense(),
          call,
          harvest.CreateExpenseInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'createInvoice':
        return verifyMutation(
          client.createInvoice(),
          call,
          harvest.CreateInvoiceInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'createProject':
        return verifyMutation(
          client.createProject(),
          call,
          harvest.CreateProjectInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'createTask':
        return verifyMutation(
          client.createTask(),
          call,
          harvest.CreateTaskInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'createTimeEntryByDuration':
        return verifyMutation(
          client.createTimeEntryByDuration(),
          call,
          harvest.CreateTimeEntryByDurationInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'createTimeEntryByStartEnd':
        return verifyMutation(
          client.createTimeEntryByStartEnd(),
          call,
          harvest.CreateTimeEntryByStartEndInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'createUser':
        return verifyMutation(
          client.createUser(),
          call,
          harvest.CreateUserInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'stopTimeEntry':
        return verifyMutation(
          client.stopTimeEntry(),
          call,
          harvest.TimeEntryActionInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'updateClient':
        return verifyMutation(
          client.updateClient(),
          call,
          harvest.UpdateClientInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'updateProject':
        return verifyMutation(
          client.updateProject(),
          call,
          harvest.UpdateProjectInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'updateTimeEntry':
        return verifyMutation(
          client.updateTimeEntry(),
          call,
          harvest.UpdateTimeEntryInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'updateUser':
        return verifyMutation(
          client.updateUser(),
          call,
          harvest.UpdateUserInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'updateContact':
        return verifyMutation(
          client.updateContact(),
          call,
          harvest.UpdateContactInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'updateCompany':
        return verifyMutation(
          client.updateCompany(),
          call,
          harvest.UpdateCompanyInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'updateTask':
        return verifyMutation(
          client.updateTask(),
          call,
          harvest.UpdateTaskInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'updateInvoice':
        return verifyMutation(
          client.updateInvoice(),
          call,
          harvest.UpdateInvoiceInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'updateExpense':
        return verifyMutation(
          client.updateExpense(),
          call,
          harvest.UpdateExpenseInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'updateEstimate':
        return verifyMutation(
          client.updateEstimate(),
          call,
          harvest.UpdateEstimateInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'deleteClient':
        return verifyMutation(
          client.deleteClient(),
          call,
          harvest.DeleteClientInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'deleteProject':
        return verifyMutation(
          client.deleteProject(),
          call,
          harvest.DeleteProjectInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'deleteTimeEntry':
        return verifyMutation(
          client.deleteTimeEntry(),
          call,
          harvest.DeleteTimeEntryInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'deleteTimeEntryExternalReference':
        return verifyMutation(
          client.deleteTimeEntryExternalReference(),
          call,
          harvest.DeleteTimeEntryInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'deleteUser':
        return verifyMutation(
          client.deleteUser(),
          call,
          harvest.DeleteUserInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'deleteContact':
        return verifyMutation(
          client.deleteContact(),
          call,
          harvest.DeleteContactInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'deleteTask':
        return verifyMutation(
          client.deleteTask(),
          call,
          harvest.DeleteTaskInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'deleteInvoice':
        return verifyMutation(
          client.deleteInvoice(),
          call,
          harvest.DeleteInvoiceInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'deleteExpense':
        return verifyMutation(
          client.deleteExpense(),
          call,
          harvest.DeleteExpenseInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );
      case 'deleteEstimate':
        return verifyMutation(
          client.deleteEstimate(),
          call,
          harvest.DeleteEstimateInputSchema.parse(scenario.input),
          scenario.idempotencyKey!,
        );

      case 'listProjects':
        return client.listProjects().invoke(call, harvest.ListProjectsInputSchema.parse(scenario.input));
      case 'listTimeEntries':
        return client
          .listTimeEntries()
          .invoke(call, harvest.ListTimeEntriesInputSchema.parse(scenario.input));
      case 'listClients':
        return client.listClients().invoke(call, harvest.ListClientsInputSchema.parse(scenario.input));
      case 'getClient':
        return client.getClient().invoke(call, harvest.GetClientInputSchema.parse(scenario.input));
      case 'getProject':
        return client.getProject().invoke(call, harvest.GetProjectInputSchema.parse(scenario.input));
      case 'getTimeEntry':
        return client.getTimeEntry().invoke(call, harvest.GetTimeEntryInputSchema.parse(scenario.input));
      case 'listUsers':
        return client.listUsers().invoke(call, harvest.ListUsersInputSchema.parse(scenario.input));
      case 'getUser':
        return client.getUser().invoke(call, harvest.GetUserInputSchema.parse(scenario.input));
      case 'getCurrentUser':
        return client.getCurrentUser().invoke(call, harvest.GetCurrentUserInputSchema.parse(scenario.input));
      case 'listContacts':
        return client.listContacts().invoke(call, harvest.ListContactsInputSchema.parse(scenario.input));
      case 'getContact':
        return client.getContact().invoke(call, harvest.GetContactInputSchema.parse(scenario.input));
      case 'getCompany':
        return client.getCompany().invoke(call, harvest.GetCompanyInputSchema.parse(scenario.input));
      case 'listTasks':
        return client.listTasks().invoke(call, harvest.ListTasksInputSchema.parse(scenario.input));
      case 'getTask':
        return client.getTask().invoke(call, harvest.GetTaskInputSchema.parse(scenario.input));
      case 'listInvoices':
        return client.listInvoices().invoke(call, harvest.ListInvoicesInputSchema.parse(scenario.input));
      case 'getInvoice':
        return client.getInvoice().invoke(call, harvest.GetInvoiceInputSchema.parse(scenario.input));
      case 'listExpenses':
        return client.listExpenses().invoke(call, harvest.ListExpensesInputSchema.parse(scenario.input));
      case 'getExpense':
        return client.getExpense().invoke(call, harvest.GetExpenseInputSchema.parse(scenario.input));
      case 'listEstimates':
        return client.listEstimates().invoke(call, harvest.ListEstimatesInputSchema.parse(scenario.input));
      case 'getEstimate':
        return client.getEstimate().invoke(call, harvest.GetEstimateInputSchema.parse(scenario.input));
    }
    throw new TypeError(`unknown Harvest operation ${scenario.operation}`);
  }
}

function verifyMutation<I, O>(operation: Mutation<I, O>, call: Call, input: I, key: string) {
  return invokeProductionMutation(
    operation,
    key,
    (recording) => runMutation(recording as Mutation<I, O>, call, input),
    (error) => error instanceof RetryError,
  );
}
