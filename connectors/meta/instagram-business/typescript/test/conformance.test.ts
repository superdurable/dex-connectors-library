// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { expect, it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { newConnection, newConnectionWithOperations } from '../src/index.js';
import { InstagramBusinessClient } from '../src/client.js';
import { GetAccountInputSchema, GetMediaInputSchema, ListMediaInputSchema } from '../src/generated/models.js';
import {
  answerRecordedRequest,
  loadScenarios,
  replay,
  type ExchangeRecorder,
  type Scenario,
} from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(
  new URL('../../../../../conformance/connectors/meta/instagram-business/scenarios.json', import.meta.url),
);
const connection = { provider: 'instagram-business', name: 'instagram-business' };
it.each(scenarios)('matches Go conformance: $name', (scenario) =>
  replay(scenario, invokeInstagramBusiness, '/v25.0'),
);

async function invokeInstagramBusiness(scenario: Scenario, recorder: ExchangeRecorder) {
  const credentials: Array<[typeof connection, { userAccessToken: SecretString }]> = [
    [
      connection,
      {
        userAccessToken: new SecretString(
          scenario.name.endsWith('-missing-credential') ? '' : 'test-instagram-token',
        ),
      },
    ],
  ];
  const client = new InstagramBusinessClient(
    {
      baseUrl: 'http://127.0.0.1:12345/v25.0',
      maxResponseBytes: /-oversize(?:-throttle)?$/.test(scenario.name) ? 64 : 1048576,
    },
    new StaticCredentialProvider(credentials),
    {
      send: (request) =>
        answerRecordedRequest(recorder, request, (before) => new ProviderTransportError(before)),
    },
  );
  const call = providerCall(scenario.callId, scenario.operation);
  if (scenario.operation === 'getAccount')
    return client.getAccount().invoke(call, GetAccountInputSchema.parse(scenario.input));
  if (scenario.operation === 'getMedia')
    return client.getMedia().invoke(call, GetMediaInputSchema.parse(scenario.input));
  if (scenario.operation === 'listMedia')
    return client.listMedia().invoke(call, ListMediaInputSchema.parse(scenario.input));
  throw new Error(`unknown Instagram Business operation ${scenario.operation}`);
}

it('continues to bind a listing-only client', () => {
  const client = new InstagramBusinessClient(
    {},
    { resolve: async () => ({ userAccessToken: new SecretString('test-instagram-token') }) },
  );
  const listing = client.listMedia();
  for (const bind of [newConnection, newConnectionWithOperations]) {
    const binding = bind({ listMedia: () => listing }, connection);
    expect(binding.operations.listMedia()).toBe(listing);
    expect(() => binding.operations.getMedia()).toThrow('getMedia');
  }
});

function providerCall(id: Call['id'], operationId: string): Call {
  return {
    context: {
      flowId: 'instagram-business-conformance',
      cancellationSignal: new AbortController().signal,
    } as Call['context'],
    id,
    connection,
    operation: { connectorId: 'instagram-business', operationId },
    reportProgress() {},
    writeText() {},
    hasProgressStream: () => false,
    hasTextStream: () => false,
  };
}

it.each([
  ['9007199254740991', 'found'],
  ['9007199254740993', 'invalidResponse'],
])('handles the JavaScript integer boundary for media count %s', async (count, branch) => {
  const client = new InstagramBusinessClient(
    {},
    { resolve: async () => ({ userAccessToken: new SecretString('test-instagram-token') }) },
    {
      send: async () => ({
        status: 200,
        headers: {},
        body: Buffer.from(`{"id":"12","username":"user","media_count":${count}}`),
      }),
    },
  );
  const outcome = await client
    .getAccount()
    .invoke(providerCall('76148d45-17e7-412c-9004-0e93c822db0e', 'getAccount'), { igUserId: '12' });
  expect(outcome).toMatchObject({
    kind: 'branch',
    branch,
    value:
      branch === 'found'
        ? { id: '12', username: 'user', mediaCount: Number.MAX_SAFE_INTEGER }
        : { id: '', username: '', mediaCount: 0 },
  });
});
