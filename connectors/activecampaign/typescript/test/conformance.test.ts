// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { expect, it } from 'vitest';
import {
  RetryError,
  runMutation,
  type Mutation,
  SecretString,
  StaticCredentialProvider,
  type Call,
} from '@superdurable/connectors-sdk';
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
  DeleteAccountInputSchema,
  DeleteAccountContactInputSchema,
  DeleteConnectionInputSchema,
  DeleteDealInputSchema,
  DeleteEcommerceCustomerInputSchema,
  DeleteTagInputSchema,
  type AccountContactDeletion,
  type AccountDeletion,
  type ConnectionDeletion,
  type DealDeletion,
  type DeleteAccountContactInput,
  type DeleteAccountInput,
  type DeleteConnectionInput,
  type DeleteDealInput,
  type DeleteEcommerceCustomerInput,
  type DeleteTagInput,
  type EcommerceCustomerDeletion,
  type TagDeletion,
  ListDealsInputSchema,
  GetDealInputSchema,
  ListEcommerceCustomersInputSchema,
  GetEcommerceCustomerInputSchema,
  ListEcommerceOrdersInputSchema,
  GetEcommerceOrderInputSchema,
  ListEcommerceOrderProductsInputSchema,
  GetEcommerceOrderProductInputSchema,
  ListProductsForEcommerceOrderInputSchema,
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
  invokeProductionMutation,
  scenarioCall,
  HeartbeatContext,
  loadScenarios,
  replay,
  ExchangeRecorder,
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
    'deleteAccount',
    'deleteAccountContact',
    'deleteConnection',
    'deleteDeal',
    'deleteEcommerceCustomer',
    'deleteTag',

    'listDeals',
    'getDeal',
    'listEcommerceCustomers',
    'getEcommerceCustomer',
    'listEcommerceOrders',
    'getEcommerceOrder',
    'listEcommerceOrderProducts',
    'getEcommerceOrderProduct',
    'listProductsForEcommerceOrder',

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

async function invokeActiveCampaign(
  scenario: Scenario,
  recorder: ExchangeRecorder,
  context: HeartbeatContext,
) {
  const client = new ActiveCampaignClient(
    { baseUrl: 'http://127.0.0.1:12345/api/3' },
    new StaticCredentialProvider([[connection, { apiKey: new SecretString('test-token') }]]),
    {
      send: (request) =>
        answerRecordedRequest(recorder, request, (before) => new ProviderTransportError(before)),
    },
  );
  const call = scenarioCall(scenario, connection, 'activecampaign', context, {
    reportProgress() {},
    writeText() {},
    hasProgressStream: () => false,
    hasTextStream: () => false,
  }) as Call;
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
  if (scenario.operation === 'listDeals')
    return client.listDeals().invoke(call, ListDealsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getDeal')
    return client.getDeal().invoke(call, GetDealInputSchema.parse(scenario.input));
  if (scenario.operation === 'listEcommerceCustomers')
    return client
      .listEcommerceCustomers()
      .invoke(call, ListEcommerceCustomersInputSchema.parse(scenario.input));
  if (scenario.operation === 'getEcommerceCustomer')
    return client.getEcommerceCustomer().invoke(call, GetEcommerceCustomerInputSchema.parse(scenario.input));
  if (scenario.operation === 'listEcommerceOrders')
    return client.listEcommerceOrders().invoke(call, ListEcommerceOrdersInputSchema.parse(scenario.input));
  if (scenario.operation === 'getEcommerceOrder')
    return client.getEcommerceOrder().invoke(call, GetEcommerceOrderInputSchema.parse(scenario.input));
  if (scenario.operation === 'listEcommerceOrderProducts')
    return client
      .listEcommerceOrderProducts()
      .invoke(call, ListEcommerceOrderProductsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getEcommerceOrderProduct')
    return client
      .getEcommerceOrderProduct()
      .invoke(call, GetEcommerceOrderProductInputSchema.parse(scenario.input));
  if (scenario.operation === 'listProductsForEcommerceOrder')
    return client
      .listProductsForEcommerceOrder()
      .invoke(call, ListProductsForEcommerceOrderInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteAccount') {
    const input = DeleteAccountInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.deleteAccount(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<DeleteAccountInput, AccountDeletion>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'deleteAccountContact') {
    const input = DeleteAccountContactInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.deleteAccountContact(),
      scenario.idempotencyKey!,
      (recording) =>
        runMutation(recording as Mutation<DeleteAccountContactInput, AccountContactDeletion>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'deleteConnection') {
    const input = DeleteConnectionInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.deleteConnection(),
      scenario.idempotencyKey!,
      (recording) =>
        runMutation(recording as Mutation<DeleteConnectionInput, ConnectionDeletion>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'deleteDeal') {
    const input = DeleteDealInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.deleteDeal(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<DeleteDealInput, DealDeletion>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'deleteEcommerceCustomer') {
    const input = DeleteEcommerceCustomerInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.deleteEcommerceCustomer(),
      scenario.idempotencyKey!,
      (recording) =>
        runMutation(
          recording as Mutation<DeleteEcommerceCustomerInput, EcommerceCustomerDeletion>,
          call,
          input,
        ),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'deleteTag') {
    const input = DeleteTagInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.deleteTag(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<DeleteTagInput, TagDeletion>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  throw new Error(`unknown ActiveCampaign operation ${scenario.operation}`);
}

it.each(['-9007199254740993', '9007199254740993'])(
  'rejects an unrepresentable order total %s',
  async (total) => {
    const scenario = structuredClone(scenarios.find((s) => s.name === 'getEcommerceOrder-success')!);
    const exchange = scenario.exchanges[0]!;
    const body = JSON.parse(exchange.body!) as { ecomOrder: { totalPrice: string } };
    body.ecomOrder.totalPrice = total;
    exchange.body = JSON.stringify(body);
    const recorder = new ExchangeRecorder(scenario, '/api/3');
    const result = await invokeActiveCampaign(scenario, recorder, new HeartbeatContext(undefined));
    expect(result).toMatchObject({ branch: 'invalidResponse', failure: { kind: 'PROTOCOL' } });
    expect(recorder.mismatches).toEqual([]);
  },
);
