// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { SegmentClient } from '../src/client.js';
import { CreateSourceInputSchema, DeleteSourceInputSchema, GetSourceInputSchema, ListSourcesInputSchema, UpdateSourceInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/twilio/segment/scenarios.json', import.meta.url));
const connection = { provider: 'segment', name: 'segment' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeSegment, '/api'));

async function invokeSegment(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = [[connection, { apiKey: new SecretString('sample-segment-api-key') }]];
  const client = new SegmentClient({ baseUrl: 'http://127.0.0.1:12345/api' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'segment', context, {
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  }) as Call;
  const mutation = <Input, Output>(operation: Mutation<Input, Output>, input: Input) =>
    invokeProductionMutation(operation, scenario.idempotencyKey!, recording =>
      runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
  switch (scenario.operation) {
    case 'getSource': return client.getSource().invoke(call, GetSourceInputSchema.parse(scenario.input));
    case 'listSources': return client.listSources().invoke(call, ListSourcesInputSchema.parse(scenario.input));
    case 'createSource': return mutation(client.createSource(), CreateSourceInputSchema.parse(scenario.input));
    case 'updateSource': return mutation(client.updateSource(), UpdateSourceInputSchema.parse(scenario.input));
    case 'deleteSource': return mutation(client.deleteSource(), DeleteSourceInputSchema.parse(scenario.input));
    default: throw new Error(`unknown Segment operation ${scenario.operation}`);
  }
}
