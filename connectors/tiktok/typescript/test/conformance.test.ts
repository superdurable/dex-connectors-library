// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { TikTokClient } from '../src/client.js';
import { ListCampaignsInputSchema, CreateAdInputSchema, UpdateAdInputSchema, CreateAdgroupInputSchema, UpdateAdgroupInputSchema, CreateCampaignInputSchema, UpdateCampaignInputSchema, UpdateCampaignStatusInputSchema, UpdateAdgroupStatusInputSchema, UpdateAdStatusInputSchema, ListAdgroupsInputSchema, ListAdsInputSchema, type AdWriteResult, type AdgroupWriteResult, type AdvertisingStatusResult, type CampaignWriteResult, type CreateAdInput, type CreateAdgroupInput, type CreateCampaignInput, type UpdateAdInput, type UpdateAdStatusInput, type UpdateAdgroupInput, type UpdateAdgroupStatusInput, type UpdateCampaignInput, type UpdateCampaignStatusInput } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/tiktok/scenarios.json', import.meta.url));
const connection = { provider: 'tiktok-business', name: 'tiktok-business' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeTikTok, '/open_api/v1.3'));

async function invokeTikTok(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { accessToken: SecretString }]> = [[connection, { accessToken: new SecretString('sample-tiktok-token') }]];
  const client = new TikTokClient({ baseUrl: 'http://127.0.0.1:12345/open_api/v1.3' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'tiktok-business', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  switch (scenario.operation) {
    case 'listCampaigns': return client.listCampaigns().invoke(call, ListCampaignsInputSchema.parse(scenario.input));
    case 'createAd': {
      const input = CreateAdInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.createAd(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<CreateAdInput, AdWriteResult>, call, input),
        error => error instanceof RetryError);
    }
    case 'updateAd': {
      const input = UpdateAdInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.updateAd(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<UpdateAdInput, AdWriteResult>, call, input),
        error => error instanceof RetryError);
    }
    case 'createAdgroup': {
      const input = CreateAdgroupInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.createAdgroup(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<CreateAdgroupInput, AdgroupWriteResult>, call, input),
        error => error instanceof RetryError);
    }
    case 'updateAdgroup': {
      const input = UpdateAdgroupInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.updateAdgroup(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<UpdateAdgroupInput, AdgroupWriteResult>, call, input),
        error => error instanceof RetryError);
    }
    case 'createCampaign': {
      const input = CreateCampaignInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.createCampaign(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<CreateCampaignInput, CampaignWriteResult>, call, input),
        error => error instanceof RetryError);
    }
    case 'updateCampaign': {
      const input = UpdateCampaignInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.updateCampaign(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<UpdateCampaignInput, CampaignWriteResult>, call, input),
        error => error instanceof RetryError);
    }
    case 'updateCampaignStatus': {
      const input = UpdateCampaignStatusInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.updateCampaignStatus(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<UpdateCampaignStatusInput, AdvertisingStatusResult>, call, input),
        error => error instanceof RetryError);
    }
    case 'updateAdgroupStatus': {
      const input = UpdateAdgroupStatusInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.updateAdgroupStatus(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<UpdateAdgroupStatusInput, AdvertisingStatusResult>, call, input),
        error => error instanceof RetryError);
    }
    case 'updateAdStatus': {
      const input = UpdateAdStatusInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.updateAdStatus(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<UpdateAdStatusInput, AdvertisingStatusResult>, call, input),
        error => error instanceof RetryError);
    }
    case 'listAdgroups': return client.listAdgroups().invoke(call, ListAdgroupsInputSchema.parse(scenario.input));
    case 'listAds': return client.listAds().invoke(call, ListAdsInputSchema.parse(scenario.input));
    default: throw new Error(`unknown TikTok operation ${scenario.operation}`);
  }
}
