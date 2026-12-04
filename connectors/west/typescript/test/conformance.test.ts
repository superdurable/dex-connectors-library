// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash } from 'node:crypto';
import { decodeDomainPage } from '../src/domain_page_text.js';
import { expect, it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { WestClient } from '../src/client.js';
import { answerRecordedRequest, loadScenarios, replay, type ExchangeRecorder, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/west/scenarios.json', import.meta.url));
const connection = { provider: 'west', name: 'west' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeWest, ''));

async function invokeWest(scenario: Scenario, recorder: ExchangeRecorder) {
  if (scenario.operation !== 'listDomains') throw new Error(`unknown West operation ${scenario.operation}`);
  const credentials = new StaticCredentialProvider([[connection, { username: 'zhangsan', apiPassword: new SecretString('REDACTED_API_PASSWORD') }]]);
  const maxResponseBytes = scenario.name.endsWith('-oversized') ? 8 : 2 << 20;
  const client = new WestClient({maxResponseBytes}, credentials, {
    send: async request => {
      const response = await answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
      if (response.body.length > maxResponseBytes) throw new BodyTooLargeError(response.status, response.headers);
      return response;
    },
    now: () => new Date(scenario.fixedClock ?? '2026-11-13T12:00:00Z'),
  });
  const call: Call = {
    context: { flowId: 'west-conformance', cancellationSignal: new AbortController().signal } as Call['context'],
    id: scenario.callId, connection, operation: { connectorId: 'west', operationId: scenario.operation },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
  return client.listDomains().invoke(call, scenario.input as unknown as Parameters<ReturnType<WestClient['listDomains']>['invoke']>[1]);
}

it('decodes every GBK byte pair like the Go connector', () => {
  const corpus = [0x81, 0x30, 0x81, 0x30, 10];
  for (let first = 0; first < 256; first++) {
    for (let second = 0; second < 256; second++) corpus.push(first, second, 10);
  }
  const text = decodeDomainPage(Uint8Array.from(corpus));
  expect(createHash('md5').update(text).digest('hex')).toBe('77a9979336be5167c818294226ecfa5e');
});
