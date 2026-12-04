// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { Client, ListIndicesInputSchema, ObjectInputSchema, PartialUpdateObjectInputSchema, SaveObjectInputSchema, SearchInputSchema } from '../src/index.js';
import { answerRecordedRequest, ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/algolia/scenarios.json', import.meta.url));
const connection = { provider: 'algolia', name: 'algolia' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeAlgolia, '/1'));

async function invokeAlgolia(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const sender = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const credentials = { resolve: async () => ({ applicationId: 'TESTAPP', apiKey: new SecretString('algolia-test-key') }) };
  const client = new Client({ baseUrl: 'http://127.0.0.1:12345/1' }, credentials, sender);
  const call = scenarioCall(scenario, connection, 'algolia', context, {
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  }) as Call;
  const replayMutation = <Input, Output>(operation: Mutation<Input, Output>, input: Input) =>
    invokeProductionMutation(operation, scenario.idempotencyKey!, recording =>
      runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
  switch (scenario.operation) {
    case 'getObject': return client.getObject().invoke(call, ObjectInputSchema.parse(scenario.input));
    case 'listIndices': return client.listIndices().invoke(call, ListIndicesInputSchema.parse(scenario.input));
    case 'search': return client.search().invoke(call, SearchInputSchema.parse(scenario.input));
    case 'saveObject': return replayMutation(client.saveObject(), SaveObjectInputSchema.parse(scenario.input));
    case 'partialUpdateObject': return replayMutation(client.partialUpdateObject(), PartialUpdateObjectInputSchema.parse(scenario.input));
    case 'deleteObject': return replayMutation(client.deleteObject(), ObjectInputSchema.parse(scenario.input));
    default: throw new Error(`unknown operation ${scenario.operation}`);
  }
}
