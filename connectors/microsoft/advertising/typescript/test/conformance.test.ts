// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { MicrosoftAdvertisingClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const fixtureURL = new URL('../../../../../conformance/connectors/microsoft/advertising/scenarios.json', import.meta.url);
const scenarios = loadScenarios(fixtureURL);
const connection = { provider: 'microsoft-advertising', name: 'microsoft-advertising' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeMicrosoftAdvertising, ''));

async function invokeMicrosoftAdvertising(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials = {
    oauthClientId: 'synthetic-client-id', oauthClientSecret: new SecretString('synthetic-client-secret'),
    developerToken: new SecretString('test-developer-token'),
    accessToken: new SecretString('test-microsoft-advertising-token'), refreshToken: new SecretString('synthetic-refresh-token'),
  };
  const client = new MicrosoftAdvertisingClient({
    baseUrl: 'http://127.0.0.1:12345', customerId: '73456',
  }, new StaticCredentialProvider([[connection, credentials]]), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'microsoft-advertising', context) as Call;
  if (scenario.operation === 'listCampaigns') return client.listCampaigns().invoke(call, models.ListCampaignsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listAds') return client.listAds().invoke(call, models.ListAdsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getAd') return client.getAd().invoke(call, models.GetAdInputSchema.parse(scenario.input));
  if (scenario.operation === 'createResponsiveSearchAd') return productionMutation(client.createResponsiveSearchAd(), call, models.CreateResponsiveSearchAdInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateAd') return productionMutation(client.updateAd(), call, models.UpdateAdInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteAd') return productionMutation(client.deleteAd(), call, models.DeleteAdInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listKeywords') return client.listKeywords().invoke(call, models.ListKeywordsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getKeyword') return client.getKeyword().invoke(call, models.GetKeywordInputSchema.parse(scenario.input));
  if (scenario.operation === 'createKeyword') return productionMutation(client.createKeyword(), call, models.CreateKeywordInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateKeyword') return productionMutation(client.updateKeyword(), call, models.UpdateKeywordInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteKeyword') return productionMutation(client.deleteKeyword(), call, models.DeleteKeywordInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listAdGroups') return client.listAdGroups().invoke(call, models.ListAdGroupsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getAdGroup') return client.getAdGroup().invoke(call, models.GetAdGroupInputSchema.parse(scenario.input));
  if (scenario.operation === 'createAdGroup') return productionMutation(client.createAdGroup(), call, models.CreateAdGroupInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateAdGroup') return productionMutation(client.updateAdGroup(), call, models.UpdateAdGroupInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteAdGroup') return productionMutation(client.deleteAdGroup(), call, models.DeleteAdGroupInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getCampaign') return client.getCampaign().invoke(call, models.GetCampaignInputSchema.parse(scenario.input));
  if (scenario.operation === 'createCampaign') return productionMutation(client.createCampaign(), call, models.CreateCampaignInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateCampaign') return productionMutation(client.updateCampaign(), call, models.UpdateCampaignInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteCampaign') return productionMutation(client.deleteCampaign(), call, models.DeleteCampaignInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown MicrosoftAdvertising operation ${scenario.operation}`);
}

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}
