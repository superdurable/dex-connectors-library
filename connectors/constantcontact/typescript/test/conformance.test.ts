// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type CredentialRefreshDriver, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { ConstantContactClient } from '../src/client.js';
import * as models from '../src/models.js';
import {
  answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall,
  type ExchangeRecorder, type HeartbeatContext, type Scenario,
} from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/constantcontact/scenarios.json', import.meta.url));
const connection = { provider: 'constantcontact', name: 'constantcontact' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeContactAttempt, '/v3'));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeContactAttempt(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: models.Credentials = {
    oauthClientId: 'app-id', oauthClientSecret: new SecretString('app-secret'),
    accessToken: new SecretString('sample-access-token'), refreshToken: new SecretString('sample-refresh-token'),
  };
  const refreshDriver: CredentialRefreshDriver<models.Credentials> = {
    refreshRequired: () => false,
    refresh: async () => { recorder.mismatches.push('unexpected credential refresh'); throw new Error('unexpected refresh'); },
  };
  const client = new ConstantContactClient({ baseUrl: 'http://127.0.0.1:12345/v3' }, { resolve: async () => credentials }, {
    refreshDriver,
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'constantcontact', context) as Call;
  if (scenario.operation === 'getContact') return client.getContact().invoke(call, models.GetContactInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteContactList') return productionMutation(client.deleteContactList(), call, models.DeleteContactListInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateContactList') return productionMutation(client.updateContactList(), call, models.UpdateContactListInputSchema.parse({ name: '', description: '', favorite: false, ...scenario.input }), scenario.idempotencyKey!);
  if (scenario.operation === 'createContactList') return productionMutation(client.createContactList(), call, models.CreateContactListInputSchema.parse({ favorite: false, ...scenario.input }), scenario.idempotencyKey!);
  if (scenario.operation === 'listContactLists') return client.listContactLists().invoke(call, models.ListContactListsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getContactList') return client.getContactList().invoke(call, models.GetContactListInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteContact') return productionMutation(client.deleteContact(), call, models.DeleteContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateContact') return productionMutation(client.updateContact(), call, models.UpdateContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listContacts') return client.listContacts().invoke(call, models.ListContactsInputSchema.parse(scenario.input));
  if (scenario.operation === 'createContact') return productionMutation(client.createContact(), call, models.CreateContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listActivities') return client.listActivities().invoke(call, models.ListActivitiesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getActivity') return client.getActivity().invoke(call, models.GetActivityInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteSegment') return productionMutation(client.deleteSegment(), call, models.DeleteSegmentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateSegment') return productionMutation(client.updateSegment(), call, models.UpdateSegmentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createSegment') return productionMutation(client.createSegment(), call, models.CreateSegmentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listSegments') return client.listSegments().invoke(call, models.ListSegmentsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getSegment') return client.getSegment().invoke(call, models.GetSegmentInputSchema.parse(scenario.input));
  throw new Error(`unknown Constant Contact operation ${scenario.operation}`);
}
