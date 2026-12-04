// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { expect, it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { EasemobClient } from '../src/client.js';
import { GetUserDetailInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, loadScenarios, replay, type ExchangeRecorder, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/easemob/scenarios.json', import.meta.url));
const connection = { provider: 'easemob', name: 'easemob' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeEasemob, ''));

async function invokeEasemob(scenario: Scenario, recorder: ExchangeRecorder) {
  const secret = scenario.name.endsWith('missing-credentials') ? '' : 'client-secret';
  const credentials: Array<[typeof connection, { appKey: string; clientId: string; clientSecret: SecretString }]> = [[connection, { appKey: 'demo#chat', clientId: 'client-id', clientSecret: new SecretString(secret) }]];
  const client = new EasemobClient({ baseUrl: 'https://a1.easemob.com', maxResponseBytes: scenario.name.endsWith('oversize-user') ? 120 : 65536 }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = userDetailCall(scenario.callId);
  if (scenario.operation === 'getUserDetail') return client.getUserDetail().invoke(call, GetUserDetailInputSchema.parse(scenario.input));
  throw new Error(`unknown Easemob operation ${scenario.operation}`);
}

function userDetailCall(id: string): Call {
  return {
    context: { flowId: 'easemob-conformance', cancellationSignal: new AbortController().signal } as Call['context'],
    id, connection, operation: { connectorId: 'easemob', operationId: 'getUserDetail' },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
}

it('shares token acquisition across simultaneous lookups and renews after credential rotation', async () => {
  const credentials = { appKey: 'demo#chat', clientId: 'client-id', clientSecret: new SecretString('first-secret') };
  const authorizations: string[] = [];
  let tokenRequests = 0;
  const client = new EasemobClient({ baseUrl: 'https://a1.easemob.com' }, { resolve: async () => credentials }, {
    send: async request => {
      if (request.method === 'POST') {
        tokenRequests++;
        return { status: 200, headers: {}, body: Buffer.from(JSON.stringify({ access_token: 'token-' + tokenRequests, expires_in: 60 })) };
      }
      authorizations.push(String(request.headers?.Authorization));
      return { status: 200, headers: {}, body: Buffer.from('{"count":1,"entities":[{"username":"user1","uuid":"id","created":1,"modified":2,"activated":false}]}') };
    },
  });
  const read = (id: string) => client.getUserDetail().invoke(userDetailCall(id), { userId: 'user1' });
  await Promise.all([read('one'), read('two')]);
  credentials.clientSecret = new SecretString('rotated-secret');
  await read('three');
  expect(authorizations).toEqual(['Bearer token-1', 'Bearer token-1', 'Bearer token-2']);
  expect(tokenRequests).toBe(2);
});
