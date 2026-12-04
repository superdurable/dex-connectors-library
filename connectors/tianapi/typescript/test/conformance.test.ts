// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { TianapiClient } from '../src/client.js';
import { answerRecordedRequest, loadScenarios, replay, type ExchangeRecorder, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/tianapi/scenarios.json', import.meta.url));
const connection = { provider: 'tianapi', name: 'tianapi' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeTianapi, ''));

async function invokeTianapi(scenario: Scenario, recorder: ExchangeRecorder) {
  const apiKey = scenario.name.endsWith('defect') ? '' : 'test-secret';
  const credentials: Array<[typeof connection, { key: SecretString }]> = [[connection, { key: new SecretString(apiKey) }]];
  const client = new TianapiClient({ maxResponseBytes: scenario.name.endsWith('oversized') ? 16 : 1048576 }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call: Call = {
    context: { flowId: 'tianapi-conformance', cancellationSignal: new AbortController().signal } as Call['context'],
    id: scenario.callId, connection, operation: { connectorId: 'tianapi', operationId: scenario.operation },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
  if (scenario.operation === 'getHolidayStatus') return client.getHolidayStatus().invoke(call, scenario.input as { date: string });
  throw new Error(`unknown Tianapi operation ${scenario.operation}`);
}
