// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { PineconeClient } from '../src/client.js';
import { QueryVectorsInputSchema, UpsertVectorsInputSchema, FetchVectorsInputSchema, ListVectorIDsInputSchema, DescribeIndexStatsInputSchema, UpdateVectorInputSchema, DeleteVectorsInputSchema, ClearNamespaceInputSchema } from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/pinecone/scenarios.json', import.meta.url));
const connection = { provider: 'pinecone', name: 'pinecone' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokePinecone));

async function invokePinecone(scenario: Scenario, recorder: ExchangeRecorder) {
  const sender = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const apiKey = scenario.name === 'describeIndexStats-invalidCredential' ? 'invalid\nkey' : 'pinecone-test-key';
  const client = new PineconeClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ apiKey: new SecretString(apiKey) }),
  }, { send: sender });
  const call = scenarioCall(scenario, connection, 'pinecone', {
    flowId: 'pinecone-conformance', cancellationSignal: new AbortController().signal,
  }, { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  switch (scenario.operation) {
    case 'queryVectors': return client.queryVectors().invoke(call, QueryVectorsInputSchema.parse(scenario.input));
    case 'upsertVectors': return mutation(client.upsertVectors(), call, UpsertVectorsInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'fetchVectors': return client.fetchVectors().invoke(call, FetchVectorsInputSchema.parse(scenario.input));
    case 'listVectorIDs': return client.listVectorIDs().invoke(call, ListVectorIDsInputSchema.parse(scenario.input));
    case 'describeIndexStats': return client.describeIndexStats().invoke(call, DescribeIndexStatsInputSchema.parse(scenario.input));
    case 'updateVector': return mutation(client.updateVector(), call, UpdateVectorInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'deleteVectors': return mutation(client.deleteVectors(), call, DeleteVectorsInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    case 'clearNamespace': return mutation(client.clearNamespace(), call, ClearNamespaceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
    default: throw new Error(`unknown Pinecone operation ${scenario.operation}`);
  }
}

function mutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
