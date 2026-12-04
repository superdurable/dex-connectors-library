// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { MarketoClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/adobe/marketo/scenarios.json', import.meta.url));
const connection = { provider: 'adobe', name: 'adobe-marketo' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeMarketo, '/rest'));

async function invokeMarketo(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { clientId: string; clientSecret: SecretString; accessToken: SecretString }]> = [[connection, { clientId: 'sample-client-id', clientSecret: new SecretString('sample-client-secret'), accessToken: new SecretString(/-(?:credentialLostAfterUnknown|credentialUnavailable)$/.test(scenario.name) ? '' : 'sample-access-token') }]];
  const client = new MarketoClient({
    restEndpoint: 'https://123-ABC-456.mktorest.com/rest',
    tokenEndpoint: 'https://123-ABC-456.mktorest.com/identity/oauth/token',
  }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'adobe-marketo', context) as Call;
  if (scenario.operation === 'getLead') return client.getLead().invoke(call, models.GetLeadInputSchema.parse(scenario.input));
  if (scenario.operation === 'getOpportunityByExternalID') return client.getOpportunityByExternalID().invoke(call, models.GetOpportunityByExternalIDInputSchema.parse(scenario.input));
  if (scenario.operation === 'createOpportunity') return productionMutation(client.createOpportunity(), call, models.CreateOpportunityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'upsertOpportunity') return productionMutation(client.upsertOpportunity(), call, models.UpsertOpportunityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteOpportunity') return productionMutation(client.deleteOpportunity(), call, models.DeleteOpportunityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getCompanyByExternalID') return client.getCompanyByExternalID().invoke(call, models.GetCompanyByExternalIDInputSchema.parse(scenario.input));
  if (scenario.operation === 'createCompany') return productionMutation(client.createCompany(), call, models.CreateCompanyInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'upsertCompany') return productionMutation(client.upsertCompany(), call, models.UpsertCompanyInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteCompany') return productionMutation(client.deleteCompany(), call, models.DeleteCompanyInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getActivityPagingToken') return client.getActivityPagingToken().invoke(call, models.GetActivityPagingTokenInputSchema.parse(scenario.input));
  if (scenario.operation === 'listActivityTypes') return client.listActivityTypes().invoke(call, models.ListActivityTypesInputSchema.parse(scenario.input));
  if (scenario.operation === 'listActivities') return client.listActivities().invoke(call, models.ListActivitiesInputSchema.parse(scenario.input));
  if (scenario.operation === 'createLead') return productionMutation(client.createLead(), call, models.CreateLeadInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'upsertLeadByEmail') return productionMutation(client.upsertLeadByEmail(), call, models.UpsertLeadByEmailInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'findLeadsByEmail') return client.findLeadsByEmail().invoke(call, models.FindLeadsByEmailInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateLead') return productionMutation(client.updateLead(), call, models.UpdateLeadInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Marketo operation ${scenario.operation}`);
}


function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}
