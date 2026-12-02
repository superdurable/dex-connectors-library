// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { FreshsalesClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/freshworks/freshsales/scenarios.json', import.meta.url));
const connection = { provider: 'freshsales', name: 'freshsales' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeFreshsales, '/crm/sales/api'));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeFreshsales(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = scenario.expected.failureKind === 'AUTHENTICATION' ? [] : [[connection, { apiKey: new SecretString('test-token') }]];
  const client = new FreshsalesClient({ baseUrl: 'http://127.0.0.1:12345/crm/sales/api' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'freshsales', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'listContactViews') return client.listContactViews().invoke(call, models.ListContactViewsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getContact') return client.getContact().invoke(call, models.GetContactInputSchema.parse(scenario.input));
  if (scenario.operation === 'listContacts') return client.listContacts().invoke(call, models.ListContactsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listAccountViews') return client.listAccountViews().invoke(call, models.ListAccountViewsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getAccount') return client.getAccount().invoke(call, models.GetAccountInputSchema.parse(scenario.input));
  if (scenario.operation === 'listAccounts') return client.listAccounts().invoke(call, models.ListAccountsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listDealViews') return client.listDealViews().invoke(call, models.ListDealViewsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getDeal') return client.getDeal().invoke(call, models.GetDealInputSchema.parse(scenario.input));
  if (scenario.operation === 'listDeals') return client.listDeals().invoke(call, models.ListDealsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getAppointment') return client.getAppointment().invoke(call, models.GetAppointmentInputSchema.parse(scenario.input));
  if (scenario.operation === 'listAppointments') return client.listAppointments().invoke(call, models.ListAppointmentsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getSalesActivity') return client.getSalesActivity().invoke(call, models.GetSalesActivityInputSchema.parse(scenario.input));
  if (scenario.operation === 'listSalesActivities') return client.listSalesActivities().invoke(call, models.ListSalesActivitiesInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateContact') return productionMutation(client.updateContact(), call, models.UpdateContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteContact') return productionMutation(client.deleteContact(), call, models.DeleteContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateAccount') return productionMutation(client.updateAccount(), call, models.UpdateAccountInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteAccount') return productionMutation(client.deleteAccount(), call, models.DeleteAccountInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateDeal') return productionMutation(client.updateDeal(), call, models.UpdateDealInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteDeal') return productionMutation(client.deleteDeal(), call, models.DeleteDealInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateNote') return productionMutation(client.updateNote(), call, models.UpdateNoteInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteNote') return productionMutation(client.deleteNote(), call, models.DeleteNoteInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateAppointment') return productionMutation(client.updateAppointment(), call, models.UpdateAppointmentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteAppointment') return productionMutation(client.deleteAppointment(), call, models.DeleteAppointmentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateSalesActivity') return productionMutation(client.updateSalesActivity(), call, models.UpdateSalesActivityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteSalesActivity') return productionMutation(client.deleteSalesActivity(), call, models.DeleteSalesActivityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createContact') return productionMutation(client.createContact(), call, models.CreateContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createAccount') return productionMutation(client.createAccount(), call, models.CreateAccountInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createDeal') return productionMutation(client.createDeal(), call, models.CreateDealInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createNote') return productionMutation(client.createNote(), call, models.CreateNoteInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createAppointment') return productionMutation(client.createAppointment(), call, models.CreateAppointmentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createSalesActivity') return productionMutation(client.createSalesActivity(), call, models.CreateSalesActivityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Freshsales operation ${scenario.operation}`);
}
