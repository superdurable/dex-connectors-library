// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { readFileSync } from 'node:fs';
import { RetryError, runMutation, SecretString, type Mutation, type Call } from '@superdurable/connectors-sdk';
import { answerRecordedRequest, ExchangeRecorder, HeartbeatContext, invokeProductionMutation, replay, scenarioCall, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { GeminiClient } from '../src/client.js';
import { CreateFileSearchStoreInputSchema, DeleteFileSearchStoreInputSchema, GenerateContentRequestSchema, GetFileSearchStoreInputSchema, ListFileSearchStoresInputSchema } from '../src/generated/models.js';

const fixture = process.env.CONNECTOR_CONFORMANCE_FIXTURE ?? new URL('../../../../../conformance/connectors/google/gemini/scenarios.json', import.meta.url);
const scenarios = JSON.parse(readFileSync(fixture, 'utf8')).scenarios as Scenario[];
for (const scenario of scenarios) {
  if ('pending' in scenario) throw new Error(`${scenario.name}: pending conformance scenario`);
}
const connection = { provider: 'google', name: 'gemini-default' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeGemini));

function productionMutation<I, O>(operation: Mutation<I, O>, call: Call, input: I, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<I, O>, call, input), error => error instanceof RetryError);
}

async function invokeGemini(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const sender = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new GeminiClient({ endpoint: 'http://127.0.0.1:12345/v1beta' }, {
    resolve: async () => ({ apiKey: new SecretString('AIzaSENTINEL-test-key_0123456789') }),
  }, { send: sender });
  const call = scenarioCall(scenario, connection, 'gemini', context) as Call;
  if (scenario.operation === 'createFileSearchStore') return productionMutation(client.createFileSearchStore(), call, CreateFileSearchStoreInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteFileSearchStore') return productionMutation(client.deleteFileSearchStore(), call, DeleteFileSearchStoreInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getFileSearchStore') return client.getFileSearchStore().invoke(call, GetFileSearchStoreInputSchema.parse(scenario.input));
  if (scenario.operation === 'listFileSearchStores') return client.listFileSearchStores().invoke(call, ListFileSearchStoresInputSchema.parse(scenario.input));
  return client.generateContent().invoke(call, GenerateContentRequestSchema.parse(scenario.input));
}
