// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { DatadogClient } from '../src/client.js';
import { CreateMonitorInputSchema, DeleteMonitorInputSchema, GetMonitorInputSchema, ListMonitorsInputSchema, QueryMetricsInputSchema, UpdateMonitorInputSchema } from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/datadog/scenarios.json', import.meta.url));
const connection = { provider: 'datadog', name: 'datadog' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeDatadog));

async function invokeDatadog(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const client = new DatadogClient({ baseUrl: 'http://127.0.0.1:12345' }, new StaticCredentialProvider([[connection, {
    apiKey: new SecretString('test-apikey'), applicationKey: new SecretString('test-applicationkey'),
  }]]), { send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)) });
  const call = scenarioCall(scenario, connection, 'datadog', context, {
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  }) as Call;
  const mutation = <Input, Output>(operation: Mutation<Input, Output>, input: Input) =>
    invokeProductionMutation(operation, scenario.idempotencyKey!, recording =>
      runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
  switch (scenario.operation) {
    case 'queryMetrics': return client.queryMetrics().invoke(call, QueryMetricsInputSchema.parse(scenario.input));
    case 'listMonitors': return client.listMonitors().invoke(call, ListMonitorsInputSchema.parse(scenario.input));
    case 'getMonitor': return client.getMonitor().invoke(call, GetMonitorInputSchema.parse(scenario.input));
    case 'createMonitor': return mutation(client.createMonitor(), CreateMonitorInputSchema.parse(scenario.input));
    case 'updateMonitor': return mutation(client.updateMonitor(), UpdateMonitorInputSchema.parse(scenario.input));
    case 'deleteMonitor': return mutation(client.deleteMonitor(), DeleteMonitorInputSchema.parse(scenario.input));
    default: throw new Error(`unknown Datadog operation ${scenario.operation}`);
  }
}
