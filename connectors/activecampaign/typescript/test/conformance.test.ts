// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { ActiveCampaignClient } from '../src/client.js';
import {
  ListAccountsInputSchema,
  GetAccountInputSchema,
  ListTagsInputSchema,
  GetTagInputSchema,
  ListListsInputSchema,
  GetListInputSchema,
  ListDealNotesInputSchema,
  GetDealNoteInputSchema,
  ListAccountContactsInputSchema,
  GetAccountContactInputSchema,
  ListContactListMembershipsInputSchema,
  ListContactTagsInputSchema,
  ListConnectionsInputSchema,
  GetConnectionInputSchema,
  GetContactInputSchema,
  ListContactsInputSchema,
} from '../src/generated/models.js';
import {
  answerRecordedRequest,
  loadScenarios,
  replay,
  type ExchangeRecorder,
  type Scenario,
} from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(
  new URL('../../../../conformance/connectors/activecampaign/scenarios.json', import.meta.url),
).filter((scenario) =>
  [
    'listContacts',
    'getContact',
    'listAccounts',
    'getAccount',
    'listTags',
    'getTag',
    'listLists',
    'getList',
    'listDealNotes',
    'getDealNote',
    'listAccountContacts',
    'getAccountContact',
    'listContactListMemberships',
    'listContactTags',
    'listConnections',
    'getConnection',
  ].includes(scenario.operation),
);
const connection = { provider: 'activecampaign', name: 'activecampaign' };
it.each(scenarios)('matches Go conformance: $name', (scenario) =>
  replay(scenario, invokeActiveCampaign, '/api/3'),
);

async function invokeActiveCampaign(scenario: Scenario, recorder: ExchangeRecorder) {
  const client = new ActiveCampaignClient(
    { baseUrl: 'http://127.0.0.1:12345/api/3' },
    new StaticCredentialProvider([[connection, { apiKey: new SecretString('test-token') }]]),
    {
      send: (request) =>
        answerRecordedRequest(recorder, request, (before) => new ProviderTransportError(before)),
    },
  );
  const call: Call = {
    context: {
      flowId: 'activecampaign-conformance',
      cancellationSignal: new AbortController().signal,
    } as Call['context'],
    id: scenario.callId,
    connection,
    operation: { connectorId: 'activecampaign', operationId: scenario.operation },
    reportProgress() {},
    writeText() {},
    hasProgressStream: () => false,
    hasTextStream: () => false,
  };
  if (scenario.operation === 'listContacts')
    return client.listContacts().invoke(call, ListContactsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getContact')
    return client.getContact().invoke(call, GetContactInputSchema.parse(scenario.input));
  if (scenario.operation === 'listAccounts')
    return client.listAccounts().invoke(call, ListAccountsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getAccount')
    return client.getAccount().invoke(call, GetAccountInputSchema.parse(scenario.input));
  if (scenario.operation === 'listTags')
    return client.listTags().invoke(call, ListTagsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getTag')
    return client.getTag().invoke(call, GetTagInputSchema.parse(scenario.input));
  if (scenario.operation === 'listLists')
    return client.listLists().invoke(call, ListListsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getList')
    return client.getList().invoke(call, GetListInputSchema.parse(scenario.input));
  if (scenario.operation === 'listDealNotes')
    return client.listDealNotes().invoke(call, ListDealNotesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getDealNote')
    return client.getDealNote().invoke(call, GetDealNoteInputSchema.parse(scenario.input));
  if (scenario.operation === 'listAccountContacts')
    return client.listAccountContacts().invoke(call, ListAccountContactsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getAccountContact')
    return client.getAccountContact().invoke(call, GetAccountContactInputSchema.parse(scenario.input));
  if (scenario.operation === 'listContactListMemberships')
    return client
      .listContactListMemberships()
      .invoke(call, ListContactListMembershipsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listContactTags')
    return client.listContactTags().invoke(call, ListContactTagsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listConnections')
    return client.listConnections().invoke(call, ListConnectionsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getConnection')
    return client.getConnection().invoke(call, GetConnectionInputSchema.parse(scenario.input));
  throw new Error(`unknown ActiveCampaign operation ${scenario.operation}`);
}
