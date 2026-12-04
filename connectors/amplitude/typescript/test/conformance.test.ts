// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { readFileSync } from 'node:fs';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { AmplitudeClient } from '../src/client.js';
import { SearchUsersInputSchema, ActiveUserCountsInputSchema, GetUserActivityInputSchema, IdentifyUserInputSchema, QueryChartInputSchema, TrackEventInputSchema, UnsetUserPropertyInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const packageManifest = JSON.parse(readFileSync(new URL('../dex-connector.json', import.meta.url), 'utf8')) as { factories: { operationId?: string }[] };
const supportedOperations = new Set(packageManifest.factories.map(factory => factory.operationId).filter(Boolean));
const scenarios = loadScenarios(new URL('../../../../conformance/connectors/amplitude/scenarios.json', import.meta.url))
  .filter(scenario => supportedOperations.has(scenario.operation));
const connection = { provider: 'amplitude', name: 'amplitude' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeAmplitude, ''));

async function invokeAmplitude(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString; secretKey: SecretString }]> = [[connection, { apiKey: new SecretString('sample-amplitude-api-key'), secretKey: new SecretString('sample-amplitude-secret-key') }]];
  const client = new AmplitudeClient({ baseUrl: 'http://127.0.0.1:12345' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'amplitude', context) as Call;
  const mutation = <Input, Output>(operation: Mutation<Input, Output>, input: Input) =>
    invokeProductionMutation(operation, scenario.idempotencyKey!, recording =>
      runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
  switch (scenario.operation) {
    case 'queryChart': return client.queryChart().invoke(call, QueryChartInputSchema.parse(scenario.input));
    case 'getActiveUserCounts': return client.getActiveUserCounts().invoke(call, ActiveUserCountsInputSchema.parse(scenario.input));
    case 'getUserActivity': return client.getUserActivity().invoke(call, GetUserActivityInputSchema.parse(scenario.input));
    case 'unsetUserProperty': return mutation(client.unsetUserProperty(), UnsetUserPropertyInputSchema.parse(scenario.input));
    case 'trackEvent': return mutation(client.trackEvent(), TrackEventInputSchema.parse(scenario.input));
    case 'identifyUser': return mutation(client.identifyUser(), IdentifyUserInputSchema.parse(scenario.input));
    case 'searchUsers': return client.searchUsers().invoke(call, SearchUsersInputSchema.parse(scenario.input));
    default: throw new Error(`unknown Amplitude operation ${scenario.operation}`);
  }
}
