// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { CreatioClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario, invokeProductionMutation } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/creatio/scenarios.json', import.meta.url));
const connection = { provider: 'creatio', name: 'creatio' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeCreatio, ''));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeCreatio(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { clientId: string; clientSecret: SecretString; accessToken: SecretString }]> = [[connection, { clientId: 'sample-client-id', clientSecret: new SecretString('sample-client-secret'), accessToken: new SecretString('sample-access-token') }]];
  const client = new CreatioClient({ baseUrl: 'http://127.0.0.1:12345', tokenEndpoint: 'http://127.0.0.1:12345/connect/token' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'creatio', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'getContact') return client.getContact().invoke(call, models.GetContactInputSchema.parse(scenario.input));
  if (scenario.operation === 'getLead') return client.getLead().invoke(call, models.GetLeadInputSchema.parse(scenario.input));
  if (scenario.operation === 'listLeads') return client.listLeads().invoke(call, models.ListLeadsInputSchema.parse(scenario.input));
  if (scenario.operation === 'createLead') return productionMutation(client.createLead(), call, models.CreateLeadInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateLead') return productionMutation(client.updateLead(), call, models.UpdateLeadInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteLead') return productionMutation(client.deleteLead(), call, models.DeleteLeadInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getAccount') return client.getAccount().invoke(call, models.GetAccountInputSchema.parse(scenario.input));
  if (scenario.operation === 'listAccounts') return client.listAccounts().invoke(call, models.ListAccountsInputSchema.parse(scenario.input));
  if (scenario.operation === 'createAccount') return productionMutation(client.createAccount(), call, models.CreateAccountInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateAccount') return productionMutation(client.updateAccount(), call, models.UpdateAccountInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteAccount') return productionMutation(client.deleteAccount(), call, models.DeleteAccountInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getOpportunity') return client.getOpportunity().invoke(call, models.GetOpportunityInputSchema.parse(scenario.input));
  if (scenario.operation === 'listOpportunities') return client.listOpportunities().invoke(call, models.ListOpportunitiesInputSchema.parse(scenario.input));
  if (scenario.operation === 'createOpportunity') return productionMutation(client.createOpportunity(), call, models.CreateOpportunityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateOpportunity') return productionMutation(client.updateOpportunity(), call, models.UpdateOpportunityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteOpportunity') return productionMutation(client.deleteOpportunity(), call, models.DeleteOpportunityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getActivity') return client.getActivity().invoke(call, models.GetActivityInputSchema.parse(scenario.input));
  if (scenario.operation === 'listActivities') return client.listActivities().invoke(call, models.ListActivitiesInputSchema.parse(scenario.input));
  if (scenario.operation === 'createActivity') return productionMutation(client.createActivity(), call, models.CreateActivityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateActivity') return productionMutation(client.updateActivity(), call, models.UpdateActivityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteActivity') return productionMutation(client.deleteActivity(), call, models.DeleteActivityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listContacts') return client.listContacts().invoke(call, models.ListContactsInputSchema.parse(scenario.input));
  if (scenario.operation === 'createContact') return productionMutation(client.createContact(), call, models.CreateContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateContact') return productionMutation(client.updateContact(), call, models.UpdateContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteContact') return productionMutation(client.deleteContact(), call, models.DeleteContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Creatio operation ${scenario.operation}`);
}
