// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { BrazeClient } from '../src/client.js';
import { GetUserProfileInputSchema, UpdateUserProfileInputSchema, DeleteUserProfileInputSchema, ListCampaignsInputSchema, ListCanvasesInputSchema, ListSegmentsInputSchema, TriggerCampaignSendInputSchema, TriggerCanvasSendInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, type HeartbeatContext, type ExchangeRecorder, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/braze/scenarios.json', import.meta.url));
const connection = { provider: 'braze', name: 'braze' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeBraze));

async function invokeBraze(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { restApiKey: SecretString }]> = [[connection, { restApiKey: new SecretString('sample-rest-key') }]];
  const client = new BrazeClient({ baseUrl: 'http://127.0.0.1:12345' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call: Call = {
    context: context as unknown as Call['context'],
    id: scenario.callId, connection, operation: { connectorId: 'braze', operationId: scenario.operation },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
  if (scenario.operation === 'getUserProfile') return client.getUserProfile().invoke(call, GetUserProfileInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateUserProfile') return mutation(client.updateUserProfile(), call, UpdateUserProfileInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteUserProfile') return mutation(client.deleteUserProfile(), call, DeleteUserProfileInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listCampaigns') return client.listCampaigns().invoke(call, ListCampaignsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listCanvases') return client.listCanvases().invoke(call, ListCanvasesInputSchema.parse(scenario.input));
  if (scenario.operation === 'listSegments') return client.listSegments().invoke(call, ListSegmentsInputSchema.parse(scenario.input));
  if (scenario.operation === 'triggerCampaignSend') return mutation(client.triggerCampaignSend(), call, TriggerCampaignSendInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'triggerCanvasSend') return mutation(client.triggerCanvasSend(), call, TriggerCanvasSendInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Braze operation ${scenario.operation}`);
}

function mutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
