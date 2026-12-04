// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type Scenario, type HeartbeatContext } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { ElevenLabsClient } from '../src/client.js';
import { CreateSpeechInputSchema, ListVoicesInputSchema, EditVoiceMetadataInputSchema, GetVoiceInputSchema, HistoryItemIdentityInputSchema, ListHistoryItemsInputSchema, ListModelsInputSchema, UpdateVoiceSettingsInputSchema } from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/elevenlabs/scenarios.json', import.meta.url));
const connection = { provider: 'elevenlabs', name: 'elevenlabs' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeElevenLabs));

async function invokeElevenLabs(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const sender = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new ElevenLabsClient({ baseUrl: 'http://127.0.0.1' }, {
    resolve: async () => ({ apiKey: new SecretString(scenario.name === 'listModels-defect' ? '' : 'test-key-123') }),
  }, { send: sender });
  const call = scenarioCall(scenario, connection, 'elevenlabs', context, { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'listVoices') return client.listVoices().invoke(call, ListVoicesInputSchema.parse(scenario.input));
  if (scenario.operation === 'createSpeech') return client.createSpeech().invoke(call, CreateSpeechInputSchema.parse(scenario.input));
  if (scenario.operation === 'listModels') return client.listModels().invoke(call, ListModelsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listHistoryItems') return client.listHistoryItems().invoke(call, ListHistoryItemsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getHistoryItem') return client.getHistoryItem().invoke(call, HistoryItemIdentityInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteHistoryItem') return mutation(client.deleteHistoryItem(), call, HistoryItemIdentityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getVoice') return client.getVoice().invoke(call, GetVoiceInputSchema.parse(scenario.input));
  if (scenario.operation === 'editVoiceMetadata') return mutation(client.editVoiceMetadata(), call, EditVoiceMetadataInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteVoice') return mutation(client.deleteVoice(), call, GetVoiceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateVoiceSettings') return mutation(client.updateVoiceSettings(), call, UpdateVoiceSettingsInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown ElevenLabs operation ${scenario.operation}`);
}

function mutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
