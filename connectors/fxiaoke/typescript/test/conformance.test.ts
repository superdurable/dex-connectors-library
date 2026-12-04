// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { expect, it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { FxiaokeClient } from '../src/client.js';
import { answerRecordedRequest, loadScenarios, replay, type ExchangeRecorder, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/fxiaoke/scenarios.json', import.meta.url));
const connection = { provider: 'fxiaoke', name: 'fxiaoke' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeFxiaoke, ''));

async function invokeFxiaoke(scenario: Scenario, recorder: ExchangeRecorder) {
  const appId = scenario.name.endsWith('defect') ? '' : 'FSAID_123';
  const credentials = new StaticCredentialProvider([[connection, { appId, appSecret: new SecretString('app-secret'), permanentCode: new SecretString('permanent-code') }]]);
  const traces = scenario.exchanges.map(exchange => exchange.query?.thirdTraceId?.[0] ?? '');
  const client = new FxiaokeClient({ employeeId: 'employee-123', maxResponseBytes: scenario.name.endsWith('oversized') ? 16 : 1_048_576 }, credentials, {
    traceId: () => traces.shift() ?? '',
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = catalogCall(scenario.callId);
  if (scenario.operation === 'listObjectMetadata') return client.listObjectMetadata().invoke(call);
  throw new Error('unknown Fxiaoke operation ' + scenario.operation);
}

function catalogCall(id: string): Call {
  return {
    context: { flowId: 'fxiaoke-conformance', cancellationSignal: new AbortController().signal } as Call['context'],
    id, connection, operation: { connectorId: 'fxiaoke', operationId: 'listObjectMetadata' },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
}

it('shares concurrent token requests and exchanges rotated credentials', async () => {
  const material = { appId: 'test-id', appSecret: new SecretString('first-secret'), permanentCode: new SecretString('test-code') };
  let issued = 0;
  const authorizations: string[] = [];
  const client = new FxiaokeClient({ employeeId: 'employee-123' }, { resolve: async () => material }, {
    send: async request => {
      if (new URL(request.url).pathname === '/oauth2.0/token') {
        issued++;
        return { status: 200, headers: {}, body: Buffer.from(JSON.stringify({ errorCode: 0, accessToken: 'token-' + issued, ea: 'enterprise', expiresIn: 7200 })) };
      }
      authorizations.push(String(request.headers?.Authorization));
      return { status: 200, headers: {}, body: Buffer.from('{"data":{"objects":[]}}') };
    },
  });
  const query = client.listObjectMetadata();
  await Promise.all([query.invoke(catalogCall('one')), query.invoke(catalogCall('two'))]);
  material.appSecret = new SecretString('rotated-secret');
  await query.invoke(catalogCall('three'));
  expect(authorizations).toEqual(['Bearer token-1', 'Bearer token-1', 'Bearer token-2']);
  expect(issued).toBe(2);
});
