// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { DripClient } from '../src/client.js';
import { GetSubscriberInputSchema, ListAccountsInputSchema, CampaignIdentityInputSchema, DeleteSubscriberInputSchema, ListCampaignSubscribersInputSchema, ListCampaignsInputSchema, ListSubscribersInputSchema, SubscribeToCampaignInputSchema, SubscriberCampaignIdentityInputSchema, SubscriberIdentityInputSchema, UpsertSubscriberInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/drip/scenarios.json', import.meta.url), { exactIntegerInputs: true });
const connection = { provider: 'drip', name: 'drip' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeDrip, '/v2'));

async function invokeDrip(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = scenario.name === 'listAccounts-defect' ? [] : [[connection, { apiKey: new SecretString('test-token') }]];
  const client = new DripClient({ baseUrl: 'http://127.0.0.1:12345/v2' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'drip', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'listAccounts') return client.listAccounts().invoke(call, ListAccountsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getSubscriber') return client.getSubscriber().invoke(call, GetSubscriberInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteSubscriber') return productionMutation(client.deleteSubscriber(), call, DeleteSubscriberInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'upsertSubscriber') return productionMutation(client.upsertSubscriber(), call, UpsertSubscriberInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listSubscribers') return client.listSubscribers().invoke(call, ListSubscribersInputSchema.parse(scenario.input));
  if (scenario.operation === 'unsubscribeSubscriberFromAll') return productionMutation(client.unsubscribeSubscriberFromAll(), call, SubscriberIdentityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'removeSubscriberFromCampaign') return productionMutation(client.removeSubscriberFromCampaign(), call, SubscriberCampaignIdentityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'subscribeToCampaign') return productionMutation(client.subscribeToCampaign(), call, SubscribeToCampaignInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listSubscriberCampaignSubscriptions') return client.listSubscriberCampaignSubscriptions().invoke(call, SubscriberIdentityInputSchema.parse(scenario.input));
  if (scenario.operation === 'listCampaignSubscribers') return client.listCampaignSubscribers().invoke(call, ListCampaignSubscribersInputSchema.parse(scenario.input));
  if (scenario.operation === 'pauseCampaign') return productionMutation(client.pauseCampaign(), call, CampaignIdentityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'activateCampaign') return productionMutation(client.activateCampaign(), call, CampaignIdentityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getCampaign') return client.getCampaign().invoke(call, CampaignIdentityInputSchema.parse(scenario.input));
  if (scenario.operation === 'listCampaigns') return client.listCampaigns().invoke(call, ListCampaignsInputSchema.parse(scenario.input));
  throw new Error(`unknown Drip operation ${scenario.operation}`);
}

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
