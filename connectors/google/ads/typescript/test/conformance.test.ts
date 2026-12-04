// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { AdsClient } from '../src/client.js';
import { CreateCampaignInputSchema, GetCampaignInputSchema, ListAccessibleCustomersInputSchema, ListCampaignsInputSchema, UpdateCampaignStatusInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/google/ads/scenarios.json', import.meta.url));
const connection = { provider: 'google-ads', name: 'google-ads' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeAds, ''));

async function invokeAds(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials = {
    oauthClientId: 'synthetic-client-id', oauthClientSecret: new SecretString('synthetic-client-secret'),
    accessToken: new SecretString('test-google-ads-token'), refreshToken: new SecretString('synthetic-refresh-token'),
  };
  const client = new AdsClient({ baseUrl: 'http://127.0.0.1:12345' }, new StaticCredentialProvider([[connection, credentials]]), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'google-ads', context, {
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  }) as Call;
  const mutation = <Input, Output>(operation: Mutation<Input, Output>, input: Input) =>
    invokeProductionMutation(operation, scenario.idempotencyKey!, recording =>
      runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
  switch (scenario.operation) {
    case 'listAccessibleCustomers': return client.listAccessibleCustomers().invoke(call, ListAccessibleCustomersInputSchema.parse(scenario.input));
    case 'listCampaigns': return client.listCampaigns().invoke(call, ListCampaignsInputSchema.parse(scenario.input));
    case 'getCampaign': return client.getCampaign().invoke(call, GetCampaignInputSchema.parse(scenario.input));
    case 'createCampaign': return mutation(client.createCampaign(), CreateCampaignInputSchema.parse(scenario.input));
    case 'updateCampaignStatus': return mutation(client.updateCampaignStatus(), UpdateCampaignStatusInputSchema.parse(scenario.input));
    case 'removeCampaign': return mutation(client.removeCampaign(), GetCampaignInputSchema.parse(scenario.input));
    default: throw new Error(`unknown Ads operation ${scenario.operation}`);
  }
}
