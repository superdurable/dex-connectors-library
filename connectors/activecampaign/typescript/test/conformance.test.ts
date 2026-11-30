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
  UpdateAccountInputSchema,
  type UpdateAccountInput,
  UpdateAccountContactInputSchema,
  type UpdateAccountContactInput,
  UpdateConnectionInputSchema,
  type UpdateConnectionInput,
  UpdateContactInputSchema,
  type UpdateContactInput,
  SyncContactInputSchema,
  type SyncContactInput,
  UpdateDealInputSchema,
  type UpdateDealInput,
  UpdateDealNoteInputSchema,
  type UpdateDealNoteInput,
  UpdateEcommerceCustomerInputSchema,
  type UpdateEcommerceCustomerInput,
  UpdateTagInputSchema,
  type UpdateTagInput,
  type AccountContactAssociation,
  type AccountMetadata,
  type ConnectionMetadata,
  type ContactMetadata,
  type ContactTagAssociation,
  type ContactListMembership,
  type DealMetadata,
  type DealNoteMetadata,
  type EcommerceCustomerMetadata,
  type TagMetadata,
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

import { ApplyTagToContactInputSchema, RemoveTagFromContactInputSchema, SetContactListMembershipInputSchema, type ApplyTagToContactInput, type ContactTagRemoval, type RemoveTagFromContactInput, type SetContactListMembershipInput } from "../src/generated/models.js";
import {
  CreateAccountInputSchema,
  type CreateAccountInput,
  CreateAccountContactInputSchema,
  type CreateAccountContactInput,
  CreateConnectionInputSchema,
  type CreateConnectionInput,
  CreateDealInputSchema,
  type CreateDealInput,
  CreateDealNoteInputSchema,
  type CreateDealNoteInput,
  CreateEcommerceCustomerInputSchema,
  type CreateEcommerceCustomerInput,
  CreateTagInputSchema,
  type CreateTagInput,
} from '../src/generated/models.js';

const scenarios = loadScenarios(
  new URL('../../../../conformance/connectors/activecampaign/scenarios.json', import.meta.url),
  { exactIntegerInputs: (operation) => ['createDeal', 'updateDeal'].includes(operation) },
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
    'updateAccount',
    'updateAccountContact',
    'updateConnection',
    'updateContact',
    'syncContact',
    'updateDeal',
    'updateDealNote',
    'updateEcommerceCustomer',
    'updateTag',
    'createAccount',
    'createAccountContact',
    'createConnection',
    'createDeal',
    'createDealNote',
    'createEcommerceCustomer',
    'createTag',
    'applyTagToContact',
    'removeTagFromContact',
    'subscribeContactToList',
    'unsubscribeContactFromList',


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
    new StaticCredentialProvider([[connection, { apiKey: new SecretString(scenario.name.endsWith('-credentialLostAfterUnknown') ? '' : 'test-token') }]]),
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
  if (scenario.operation === 'updateAccount') {
    const input = UpdateAccountInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.updateAccount(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<UpdateAccountInput, AccountMetadata>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'updateAccountContact') {
    const input = UpdateAccountContactInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.updateAccountContact(),
      scenario.idempotencyKey!,
      (recording) =>
        runMutation(recording as Mutation<UpdateAccountContactInput, AccountContactAssociation>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'updateConnection') {
    const input = UpdateConnectionInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.updateConnection(),
      scenario.idempotencyKey!,
      (recording) =>
        runMutation(recording as Mutation<UpdateConnectionInput, ConnectionMetadata>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'updateContact') {
    const input = UpdateContactInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.updateContact(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<UpdateContactInput, ContactMetadata>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'syncContact') {
    const input = SyncContactInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.syncContact(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<SyncContactInput, ContactMetadata>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'updateDeal') {
    const input = UpdateDealInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.updateDeal(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<UpdateDealInput, DealMetadata>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'updateDealNote') {
    const input = UpdateDealNoteInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.updateDealNote(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<UpdateDealNoteInput, DealNoteMetadata>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'updateEcommerceCustomer') {
    const input = UpdateEcommerceCustomerInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.updateEcommerceCustomer(),
      scenario.idempotencyKey!,
      (recording) =>
        runMutation(
          recording as Mutation<UpdateEcommerceCustomerInput, EcommerceCustomerMetadata>,
          call,
          input,
        ),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'updateTag') {
    const input = UpdateTagInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.updateTag(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<UpdateTagInput, TagMetadata>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'createAccount') {
    const input = CreateAccountInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.createAccount(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<CreateAccountInput, AccountMetadata>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'createAccountContact') {
    const input = CreateAccountContactInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.createAccountContact(),
      scenario.idempotencyKey!,
      (recording) =>
        runMutation(
          recording as Mutation<CreateAccountContactInput, AccountContactAssociation>,
          call,
          input,
        ),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'createConnection') {
    const input = CreateConnectionInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.createConnection(),
      scenario.idempotencyKey!,
      (recording) =>
        runMutation(recording as Mutation<CreateConnectionInput, ConnectionMetadata>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'createDeal') {
    const input = CreateDealInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.createDeal(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<CreateDealInput, DealMetadata>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'createDealNote') {
    const input = CreateDealNoteInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.createDealNote(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<CreateDealNoteInput, DealNoteMetadata>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'createEcommerceCustomer') {
    const input = CreateEcommerceCustomerInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.createEcommerceCustomer(),
      scenario.idempotencyKey!,
      (recording) =>
        runMutation(
          recording as Mutation<CreateEcommerceCustomerInput, EcommerceCustomerMetadata>,
          call,
          input,
        ),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'createTag') {
    const input = CreateTagInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.createTag(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<CreateTagInput, TagMetadata>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'applyTagToContact') {
    const input = ApplyTagToContactInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.applyTagToContact(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<ApplyTagToContactInput, ContactTagAssociation>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'removeTagFromContact') {
    const input = RemoveTagFromContactInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.removeTagFromContact(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<RemoveTagFromContactInput, ContactTagRemoval>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'subscribeContactToList') {
    const input = SetContactListMembershipInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.subscribeContactToList(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<SetContactListMembershipInput, ContactListMembership>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'unsubscribeContactFromList') {
    const input = SetContactListMembershipInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.unsubscribeContactFromList(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<SetContactListMembershipInput, ContactListMembership>, call, input),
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
