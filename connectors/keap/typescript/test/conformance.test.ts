// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { KeapClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, loadScenarios, replay, type ExchangeRecorder, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/keap/scenarios.json', import.meta.url))
  .filter(scenario => /^(get|list)/.test(scenario.operation));
const connection = { provider: 'keap', name: 'keap' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeKeap, ''));

async function invokeKeap(scenario: Scenario, recorder: ExchangeRecorder) {
  const credentials: Array<[typeof connection, { personalAccessToken: SecretString }]> = [[connection, { personalAccessToken: new SecretString('sample-keap-personal-access-token') }]];
  const client = new KeapClient({ baseUrl: 'http://127.0.0.1:12345' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call: Call = {
    context: { flowId: 'keap-conformance', cancellationSignal: new AbortController().signal } as Call['context'],
    id: scenario.callId, connection, operation: { connectorId: 'keap', operationId: scenario.operation },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
  if (scenario.operation === 'getContact') return client.getContact().invoke(call, models.GetContactInputSchema.parse(scenario.input));
  if (scenario.operation === 'listContacts') return client.listContacts().invoke(call, models.ListContactsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getCompany') return client.getCompany().invoke(call, models.CompanyIDInputSchema.parse(scenario.input));
  if (scenario.operation === 'listCompanies') return client.listCompanies().invoke(call, models.ListCompaniesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getContactNote') return client.getContactNote().invoke(call, models.ContactNoteIDInputSchema.parse(scenario.input));
  if (scenario.operation === 'listContactNotes') return client.listContactNotes().invoke(call, models.ListContactNotesInputSchema.parse(scenario.input));
  if (scenario.operation === 'listContactTags') return client.listContactTags().invoke(call, models.ListContactTagsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getOrder') return client.getOrder().invoke(call, models.OrderIDInputSchema.parse(scenario.input));
  if (scenario.operation === 'listOrders') return client.listOrders().invoke(call, models.ListOrdersInputSchema.parse(scenario.input));
  if (scenario.operation === 'getProduct') return client.getProduct().invoke(call, models.ProductIDInputSchema.parse(scenario.input));
  if (scenario.operation === 'listProducts') return client.listProducts().invoke(call, models.ListProductsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listEmails') return client.listEmails().invoke(call, models.ListEmailsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listFiles') return client.listFiles().invoke(call, models.ListFilesInputSchema.parse(scenario.input));
  throw new Error(`unknown Keap operation ${scenario.operation}`);
}
