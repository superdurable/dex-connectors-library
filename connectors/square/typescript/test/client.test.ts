// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import { SecretString, type Call } from '@superdurable/connectors-sdk';
import { Client } from '../src/client.js';

const call = { context: { cancellationSignal: new AbortController().signal }, id: 'test-call' } as Call;
const credentials = { resolve: async () => ({ accessToken: new SecretString('test-token') }) };

describe('Square client', () => {
  it('uses configured timeout and Go path escaping', async () => {
    const requests: Array<{ url: string; timeoutMs?: number }> = [];
    const client = new Client({ baseUrl: 'http://127.0.0.1:28710/v2', timeoutMs: 1450 }, credentials, {
      send: async request => { requests.push({ url: request.url, timeoutMs: request.timeoutMs }); return { status: 200, headers: {}, body: Buffer.from('{"payment":{"id":"pay_1"}}') }; },
    });
    const result = await client.getPayment().invoke(call, { paymentId: "a!$&+,:;=@b" });
    expect(result.kind).toBe('branch');
    expect(requests).toEqual([{ url: 'http://127.0.0.1:28710/v2/payments/a%21$&+%2C:%3B=@b', timeoutMs: 1450 }]);
  });
  it('uses Go query escaping for payment cursors', async () => {
    const requests: string[] = [];
    const client = new Client({ baseUrl: 'http://127.0.0.1:28710/v2' }, credentials, {
      send: async request => { requests.push(request.url); return { status: 200, headers: {}, body: Buffer.from('{"payments":[],"cursor":""}') }; },
    });
    const result = await client.listPayments().invoke(call, { cursor: "a*~ !'()+b" });
    expect(result.kind).toBe('branch');
    expect(requests).toEqual(['http://127.0.0.1:28710/v2/payments?cursor=a%2A~+%21%27%28%29%2Bb']);
  });
  it('classifies an oversized 429 by status before body size', async () => {
    const client = new Client({ baseUrl: 'http://127.0.0.1:28710/v2', maxResponseBytes: 1 }, credentials, {
      send: async () => ({ status: 429, headers: { 'retry-after': '2' }, body: Buffer.alloc(100_000) }),
    });
    const result = await client.listPayments().invoke(call, {});
    expect(result.kind).toBe('retry');
    if (result.kind === 'retry') expect(result.failure.kind).toBe('RATE_LIMIT');
  });
  it('selects defect for missing credentials only before any possible earlier send', async () => {
    const requests: string[] = [];
    const client = new Client({ baseUrl: 'http://127.0.0.1:28710/v2' }, { resolve: async () => ({ accessToken: new SecretString('') }) }, {
      send: async request => { requests.push(request.url); return { status: 500, headers: {}, body: Buffer.from('{}') }; },
    });
    const guardedWrites = {
      completePayment: (attemptCall: Call) => client.completePayment().invoke(attemptCall, { paymentId: 'pay_101' }),
      cancelPayment: (attemptCall: Call) => client.cancelPayment().invoke(attemptCall, { paymentId: 'pay_101' }),
      updateOrder: (attemptCall: Call) => client.updateOrder().invoke(attemptCall, { orderId: 'order_101', version: 1, referenceId: 'web_102' }),
    };
    for (const [operation, write] of Object.entries(guardedWrites)) {
      const first = await write(attemptCall(1));
      expect(first.kind === 'branch' ? first.branch : first.kind, operation).toBe('defect');
      const later = await write(attemptCall(2));
      expect(later.kind, operation).toBe('retry');
      if (later.kind === 'retry') expect(later.failure.kind, operation).toBe('AUTHENTICATION');
    }
    expect(requests).toEqual([]);
  });
});

function attemptCall(attempt: number): Call {
  return { context: { cancellationSignal: new AbortController().signal, attempt }, id: 'test-call', idempotencyKey: 'dex-test-key' } as unknown as Call;
}
