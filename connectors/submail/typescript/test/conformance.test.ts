// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { expect, it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { SubmailClient } from '../src/client.js';
import {
  answerRecordedRequest,
  loadScenarios,
  replay,
  type ExchangeRecorder,
  type Scenario,
} from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(
  new URL('../../../../conformance/connectors/submail/scenarios.json', import.meta.url),
);
const connection = { provider: 'submail', name: 'submail' };
it.each(scenarios)('matches Go conformance: $name', (scenario) => replay(scenario, invokeSubmail, ''));

async function invokeSubmail(scenario: Scenario, recorder: ExchangeRecorder) {
  if (scenario.operation !== 'getSMSBalance')
    throw new Error(`unknown Submail operation ${scenario.operation}`);
  const isDefect = scenario.name.endsWith('-defect');
  const encoded = scenario.name.endsWith('-encoded-form');
  const credentials = new StaticCredentialProvider([
    [
      connection,
      {
        appId: isDefect ? '' : encoded ? 'app+20%' : 'test-app-id',
        appKey: new SecretString(encoded ? 'test&key+中文=' : 'test-app-key'),
      },
    ],
  ]);
  const client = new SubmailClient(
    scenario.name.startsWith('getSMSBalance-oversized') ? { maxResponseBytes: 16 } : {},
    credentials,
    {
      send: (request) =>
        answerRecordedRequest(recorder, request, (before) => new ProviderTransportError(before)),
    },
  );
  const call: Call = {
    context: {
      flowId: 'submail-conformance',
      cancellationSignal: new AbortController().signal,
    } as Call['context'],
    id: scenario.callId,
    connection,
    operation: { connectorId: 'submail', operationId: scenario.operation },
    reportProgress() {},
    writeText() {},
    hasProgressStream: () => false,
    hasTextStream: () => false,
  };
  return client
    .getSMSBalance()
    .invoke(
      call,
      scenario.input as unknown as Parameters<ReturnType<SubmailClient['getSMSBalance']>['invoke']>[1],
    );
}

it('uses Retry-After when the HTTP reader interrupts an oversized 429', async () => {
  const client = new SubmailClient(
    {},
    { resolve: async () => ({ appId: 'test-app-id', appKey: new SecretString('test-app-key') }) },
    {
      send: async () => {
        throw new BodyTooLargeError(429, { 'retry-after': '7' });
      },
    },
  );
  const exchange = await client.request({
    context: { cancellationSignal: new AbortController().signal },
  } as Call);
  expect(exchange.response?.status).toBe(429);
  expect(exchange.retryAfterMs).toBe(7000);
});

it('uses connection defaults and preserves host-root overrides', async () => {
  const credentials = {
    resolve: async () => ({ appId: 'test-app-id', appKey: new SecretString('test-app-key') }),
  };
  expect(() => new SubmailClient({ baseUrl: 'https://example.org/sms' }, credentials)).toThrow();
  for (const [config, root, limit] of [
    [{ baseUrl: '', timeoutMs: 0, maxResponseBytes: 0 }, 'https://api-v4.mysubmail.com', 4096],
    [{ baseUrl: 'http://127.0.0.1:8080/', maxResponseBytes: 17 << 20 }, 'http://127.0.0.1:8080', 17 << 20],
  ] as const) {
    let recorded: { url: string; limit: number } | undefined;
    const client = new SubmailClient(config, credentials, {
      send: async (request) => {
        recorded = { url: request.url, limit: request.maxResponseBytes };
        return { status: 200, headers: {}, body: new Uint8Array() };
      },
    });
    await client.request({ context: { cancellationSignal: new AbortController().signal } } as Call);
    expect(recorded).toEqual({ url: root + '/balance/sms.json', limit });
  }
});
