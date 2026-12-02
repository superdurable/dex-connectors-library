// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { SendGridClient } from '../src/client.js';
import { ContactIDInputSchema, CreateListInputSchema, GetStatsInputSchema, ListContactsInputSchema, ListIDInputSchema, ListListsInputSchema, ListTemplatesInputSchema, SearchContactsInputSchema, SendMailInputSchema, UpdateListInputSchema, UpsertContactInputSchema, type ContactIDInput, type ContactJobOutput, type CreateListInput, type DeletedListOutput, type ListIDInput, type MarketingList, type SendMailInput, type SendMailOutput, type UpdateListInput, type UpsertContactInput } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/sendgrid/scenarios.json', import.meta.url), { exactIntegerInputs: true });
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeSendGrid));

async function invokeSendGrid(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const send = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new SendGridClient({}, {
    resolve: async () => ({ apiKey: new SecretString('test-key-123') }),
  }, { send });
  const call = scenarioCall(scenario, { provider: 'sendgrid', name: 'sendgrid' }, 'sendgrid', context, {
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  }) as Call;
  switch (scenario.operation) {
    case 'getStats': return client.getStats().invoke(call, GetStatsInputSchema.parse(scenario.input));
    case 'listTemplates': return client.listTemplates().invoke(call, ListTemplatesInputSchema.parse(scenario.input));
    case 'getContact': return client.getContact().invoke(call, ContactIDInputSchema.parse(scenario.input));
    case 'searchContacts': return client.searchContacts().invoke(call, SearchContactsInputSchema.parse(scenario.input));
    case 'listContacts': return client.listContacts().invoke(call, ListContactsInputSchema.parse(scenario.input));
    case 'upsertContact': {
      const input = UpsertContactInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.upsertContact(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<UpsertContactInput, ContactJobOutput>, call, input), error => error instanceof RetryError);
    }
    case 'deleteContact': {
      const input = ContactIDInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.deleteContact(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<ContactIDInput, ContactJobOutput>, call, input), error => error instanceof RetryError);
    }
    case 'getList': return client.getList().invoke(call, ListIDInputSchema.parse(scenario.input));
    case 'listLists': return client.listLists().invoke(call, ListListsInputSchema.parse(scenario.input));
    case 'updateList': {
      const input = UpdateListInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.updateList(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<UpdateListInput, MarketingList>, call, input), error => error instanceof RetryError);
    }
    case 'deleteList': {
      const input = ListIDInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.deleteList(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<ListIDInput, DeletedListOutput>, call, input), error => error instanceof RetryError);
    }
    case 'createList': {
      const input = CreateListInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.createList(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<CreateListInput, MarketingList>, call, input), error => error instanceof RetryError);
    }
    case 'sendMail': {
      const input = SendMailInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.sendMail(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<SendMailInput, SendMailOutput>, call, input), error => error instanceof RetryError);
    }
    default: throw new Error(`unknown SendGrid operation ${scenario.operation}`);
  }
}
