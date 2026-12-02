// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { FreshsalesClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, loadScenarios, replay, type ExchangeRecorder, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const operations = new Set(['listContactViews', 'getContact', 'listContacts', 'listAccountViews', 'getAccount', 'listAccounts', 'listDealViews', 'getDeal', 'listDeals', 'getAppointment', 'listAppointments', 'getSalesActivity', 'listSalesActivities']);
const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/freshworks/freshsales/scenarios.json', import.meta.url))
  .filter(scenario => operations.has(scenario.operation));
const connection = { provider: 'freshsales', name: 'freshsales' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeFreshsales, '/crm/sales/api'));

async function invokeFreshsales(scenario: Scenario, recorder: ExchangeRecorder) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = scenario.expected.failureKind === 'AUTHENTICATION' ? [] : [[connection, { apiKey: new SecretString('test-token') }]];
  const client = new FreshsalesClient({ baseUrl: 'http://127.0.0.1:12345/crm/sales/api' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call: Call = {
    context: { flowId: 'freshsales-conformance', cancellationSignal: new AbortController().signal } as Call['context'],
    id: scenario.callId, connection, operation: { connectorId: 'freshsales', operationId: scenario.operation },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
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
  throw new Error(`unknown Freshsales operation ${scenario.operation}`);
}
