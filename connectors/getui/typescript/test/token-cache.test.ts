// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { expect, it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { GetuiClient } from '../src/client.js';

class TokenExchange {
  attempts = 0;
  release!: () => void;
  private readonly gate = new Promise<void>((resolve) => {
    this.release = resolve;
  });

  async send() {
    const token = 'token-' + ++this.attempts;
    await this.gate;
    return {
      status: 200,
      headers: {},
      body: Buffer.from(
        JSON.stringify({
          code: 0,
          data: { token, expire_time: '4102444800000' },
        }),
      ),
    };
  }
}

it('shares concurrent auth exchanges and isolates a rotated MasterSecret', async () => {
  const exchange = new TokenExchange();
  const credentials = { appId: 'test-app', appKey: 'test-key', masterSecret: 'first' };
  const connection = { provider: 'getui', name: 'getui' };
  const provider = new GetuiClient(
    {},
    new StaticCredentialProvider([
      [
        connection,
        {
          appId: credentials.appId,
          appKey: new SecretString(credentials.appKey),
          masterSecret: new SecretString(credentials.masterSecret),
        },
      ],
    ]),
    { now: () => new Date('2026-01-01T00:00:00Z'), send: () => exchange.send() },
  );
  const call: Call = {
    context: { flowId: 'getui-tokens', cancellationSignal: new AbortController().signal } as Call['context'],
    id: 'report',
    connection,
    operation: { connectorId: 'getui', operationId: 'getDailyPushReport' },
    reportProgress() {},
    writeText() {},
    hasProgressStream: () => false,
    hasTextStream: () => false,
  };
  const first = provider.tokenFor(call, credentials);
  const follower = provider.tokenFor(call, credentials);
  expect(exchange.attempts).toBe(1);
  exchange.release();
  expect(await Promise.all([first, follower])).toEqual([{ token: 'token-1' }, { token: 'token-1' }]);
  expect(await provider.tokenFor(call, { ...credentials, masterSecret: 'second' })).toEqual({
    token: 'token-2',
  });
  expect(await provider.tokenFor(call, credentials)).toEqual({ token: 'token-1' });
  expect(exchange.attempts).toBe(2);
});
