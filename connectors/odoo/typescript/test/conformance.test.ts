// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { OdooClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/odoo/scenarios.json', import.meta.url), { exactIntegerInputs: true });
const connection = { provider: 'odoo', name: 'odoo' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeOdoo, ''));

async function invokeOdoo(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = [[connection, { apiKey: new SecretString('sample-odoo-api-key') }]];
  const client = new OdooClient({ baseUrl: 'http://127.0.0.1:12345', database: 'mycompany' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'odoo', context) as Call;
  if (scenario.operation === 'searchPartners') return client.searchPartners().invoke(call, models.SearchPartnersInputSchema.parse(scenario.input));
  if (scenario.operation === 'listContacts') return client.listContacts().invoke(call, models.ListContactsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getContact') return client.getContact().invoke(call, models.GetContactInputSchema.parse(scenario.input));
  if (scenario.operation === 'createContact') return productionMutation(client.createContact(), call, models.CreateContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateContact') return productionMutation(client.updateContact(), call, models.UpdateContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteContact') return productionMutation(client.deleteContact(), call, models.DeleteContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listOpportunities') return client.listOpportunities().invoke(call, models.ListOpportunitiesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getOpportunity') return client.getOpportunity().invoke(call, models.GetOpportunityInputSchema.parse(scenario.input));
  if (scenario.operation === 'createOpportunity') return productionMutation(client.createOpportunity(), call, models.CreateOpportunityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateOpportunity') return productionMutation(client.updateOpportunity(), call, models.UpdateOpportunityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteOpportunity') return productionMutation(client.deleteOpportunity(), call, models.DeleteOpportunityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listRecords') return client.listRecords().invoke(call, models.ListRecordsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getRecord') return client.getRecord().invoke(call, models.GetRecordInputSchema.parse(scenario.input));
  if (scenario.operation === 'createRecord') return productionMutation(client.createRecord(), call, models.CreateRecordInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateRecord') return productionMutation(client.updateRecord(), call, models.UpdateRecordInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteRecord') return productionMutation(client.deleteRecord(), call, models.DeleteRecordInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Odoo operation ${scenario.operation}`);
}

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}
