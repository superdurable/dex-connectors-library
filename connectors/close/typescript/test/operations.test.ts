// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import { SecretString, type Call } from '@superdurable/connectors-sdk';
import { AddressRefusal, BodyTooLargeError } from '@superdurable/connectors-sdk/providerhttp';
import { CloseClient } from '../src/client.js';

import { Connection, newConnection, newConnectionWithOperations } from '../src/index.js';

const call = { id: 'close-test', context: { cancellationSignal: new AbortController().signal } } as Call;

describe('Close operations', () => {
  it('uses the default list limit and Basic credentials', async () => {
    const requests: Array<{ url: string; authorization: string }> = [];
    const client = new CloseClient(
      { baseUrl: 'http://127.0.0.1:21201/api/v1' },
      {
        resolve: async () => ({ apiKey: new SecretString('test-secret-key') }),
      },
      {
        send: async (request) => {
          requests.push({ url: request.url, authorization: request.headers?.Authorization ?? '' });
          return {
            status: 200,
            headers: {},
            body: Buffer.from('{"data":[{"id":"lead_1","name":"Meridian"}],"has_more":false}'),
          };
        },
      },
    );
    const result = await client.listLeads().invoke(call, { skip: 2 });
    expect(result.kind).toBe('branch');
    if (result.kind !== 'branch') throw new Error('expected a listed branch');
    expect(result.branch).toBe('listed');
    expect(requests).toEqual([
      {
        url: 'http://127.0.0.1:21201/api/v1/lead/?_skip=2&_limit=100',
        authorization: 'Basic dGVzdC1zZWNyZXQta2V5Og==',
      },
    ]);
  });

  it('rejects an invalid lead ID before resolving a credential', async () => {
    const client = new CloseClient(
      {},
      {
        resolve: async () => {
          throw new Error('must not resolve');
        },
      },
    );
    const result = await client.getLead().invoke(call, { leadId: 'contact_1' });
    expect(result.kind).toBe('branch');
    if (result.kind !== 'branch') throw new Error('expected a defect branch');
    expect(result.branch).toBe('defect');
  });

  it('retries a refused provider address', async () => {
    const client = new CloseClient(
      {},
      {
        resolve: async () => ({ apiKey: new SecretString('test-secret-key') }),
      },
      {
        send: async () => {
          throw new AddressRefusal('host has no resolved address');
        },
      },
    );
    const result = await client.listLeads().invoke(call, { skip: 0 });
    expect(result.kind).toBe('retry');
    if (result.kind !== 'retry') throw new Error('expected a retry');
    expect(result.failure.kind).toBe('AVAILABILITY');
  });
});

it('retains the two-Query connection contract for existing callers', () => {
  const client = new CloseClient({}, { resolve: async () => ({ apiKey: new SecretString('example-key') }) });
  const original = { listLeads: () => client.listLeads(), getLead: () => client.getLead() };
  const reference = { provider: 'close', name: 'close' };
  const typed: Connection = newConnectionWithOperations(original, reference);
  expect(typed.operations).toBe(original);
  expect(newConnection(original, reference).operations.getLead().definition().operation.operationId).toBe(
    'getLead',
  );
  expect(new Connection(reference, original).operations.listLeads().definition().operation.operationId).toBe(
    'listLeads',
  );
});

it('keeps a deletion with unavailable credentials retryable after an earlier attempt', async () => {
  const client = new CloseClient(
    {},
    {
      resolve: async () => {
        throw new Error('missing key');
      },
    },
  );
  const first = await client.deleteContact().invoke(call, { contactId: 'cont_test' });
  expect(first).toMatchObject({ kind: 'branch', branch: 'defect', failure: { kind: 'AUTHENTICATION' } });
  const prior = { ...call, context: { ...call.context, attempt: 2 } };
  const second = await client.deleteContact().invoke(prior, { contactId: 'cont_test' });
  expect(second).toMatchObject({ kind: 'retry', failure: { kind: 'TRANSPORT' } });
});

it.each([
  [200, 'RESPONSE_TOO_LARGE'],
  [403, 'TRANSPORT'],
  [429, 'RATE_LIMIT'],
  [503, 'AVAILABILITY'],
] as const)('classifies an oversized deletion reply with HTTP %i', async (status, kind) => {
  const client = new CloseClient(
    { maxResponseBytes: 5 },
    {
      resolve: async () => ({ apiKey: new SecretString('example-key') }),
    },
    {
      send: async () => {
        throw new BodyTooLargeError(status, { 'retry-after': '3' });
      },
    },
  );
  const result = await client.deleteTask().invoke(call, { taskId: 'task_example' });
  expect(result).toMatchObject({ kind: 'retry', failure: { kind } });
  if (status === 429 || status === 503) expect(result).toHaveProperty('retryAfterMs', 3000);
});
