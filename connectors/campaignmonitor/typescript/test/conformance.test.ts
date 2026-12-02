// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, type ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { CampaignMonitorClient } from '../src/client.js';
import * as models from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/campaignmonitor/scenarios.json', import.meta.url), { exactIntegerInputs: true });
const connection = { provider: 'campaignmonitor', name: 'campaignmonitor' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeCampaignMonitor, '/api/v3.3'));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeCampaignMonitor(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const sender = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new CampaignMonitorClient({ baseUrl: 'http://127.0.0.1:12345/api/v3.3' }, {
    resolve: async () => ({ apiKey: new SecretString(scenario.name === 'listClients-defect' ? '' : 'test-token') }),
  }, { send: sender });
  const call = scenarioCall(scenario, connection, 'campaignmonitor', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'listClients') return client.listClients().invoke(call, models.ListClientsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listCampaigns') return client.listCampaigns().invoke(call, models.ListCampaignsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getCampaignSummary') return client.getCampaignSummary().invoke(call, models.GetCampaignSummaryInputSchema.parse(scenario.input));
  if (scenario.operation === 'createDraftCampaign') return productionMutation(client.createDraftCampaign(), call, models.CreateDraftCampaignInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendCampaign') return productionMutation(client.sendCampaign(), call, models.SendCampaignInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendCampaignPreview') return productionMutation(client.sendCampaignPreview(), call, models.SendCampaignPreviewInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'unscheduleCampaign') return productionMutation(client.unscheduleCampaign(), call, models.UnscheduleCampaignInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteCampaign') return productionMutation(client.deleteCampaign(), call, models.DeleteCampaignInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listSegments') return client.listSegments().invoke(call, models.ListSegmentsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getSegment') return client.getSegment().invoke(call, models.GetSegmentInputSchema.parse(scenario.input));
  if (scenario.operation === 'createSegment') return productionMutation(client.createSegment(), call, models.CreateSegmentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateSegment') return productionMutation(client.updateSegment(), call, models.UpdateSegmentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteSegment') return productionMutation(client.deleteSegment(), call, models.DeleteSegmentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getList') return client.getList().invoke(call, models.GetListInputSchema.parse(scenario.input));
  if (scenario.operation === 'createList') return productionMutation(client.createList(), call, models.CreateListInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateList') return productionMutation(client.updateList(), call, models.UpdateListInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteList') return productionMutation(client.deleteList(), call, models.DeleteListInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listSubscribers') return client.listSubscribers().invoke(call, models.ListSubscribersInputSchema.parse(scenario.input));
  if (scenario.operation === 'listSubscriberLists') return client.listSubscriberLists().invoke(call, models.ListSubscriberListsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getSubscriber') return client.getSubscriber().invoke(call, models.GetSubscriberInputSchema.parse(scenario.input));
  if (scenario.operation === 'upsertSubscriber') return productionMutation(client.upsertSubscriber(), call, models.UpsertSubscriberInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateSubscriber') return productionMutation(client.updateSubscriber(), call, models.UpdateSubscriberInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteSubscriber') return productionMutation(client.deleteSubscriber(), call, models.DeleteSubscriberInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'unsubscribeSubscriber') return productionMutation(client.unsubscribeSubscriber(), call, models.UnsubscribeSubscriberInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown CampaignMonitor operation ${scenario.operation}`);
}
