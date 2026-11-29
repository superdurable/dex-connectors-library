// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { describe, expect, it } from 'vitest';
import { SecretString, type Call } from '@superdurable/connectors-sdk';
import { BodyTooLargeError } from '@superdurable/connectors-sdk/providerhttp';
import { newConnectionWithOperations, type Connection } from '../src/index.js';
import { CodaClient, type CodaRequestSender } from '../src/client.js';

const connection = { provider: 'coda', name: 'coda' };
const call: Call = {
  context: { flowId: 'coda-unit', cancellationSignal: new AbortController().signal } as Call['context'],
  id: 'unit-call', connection, operation: { connectorId: 'coda', operationId: 'listRows' },
  reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
};

describe('Coda operation boundaries', () => {
  it('rejects invalid IDs and limits before resolving a credential or sending a request', async () => {
    let resolved = 0;
    let sent = 0;
    const client = new CodaClient({}, {
      resolve: async () => { resolved++; return { apiToken: new SecretString('inert-token') }; },
    }, { send: async () => { sent++; throw new Error('unexpected request'); } });
    const result = await client.listRows().invoke(call, { docId: 'bad/doc', tableId: 'grid-rows', limit: 501 });
    expect(result.kind).toBe('branch');
    if (result.kind !== 'branch') throw new Error('expected a terminal branch');
    expect(result.branch).toBe('defect');
    expect(result.failure?.kind).toBe('VALIDATION');
    expect(resolved).toBe(0);
    expect(sent).toBe(0);
  });

  it('resolves credentials on each call and never exposes provider error bodies', async () => {
    const tokens: string[] = [];
    let credentialVersion = 0;
    const sender: CodaRequestSender = async request => {
      tokens.push(request.headers?.Authorization ?? '');
      return { status: 401, headers: {}, body: Buffer.from('{"message":"private sentinel"}') };
    };
    const client = new CodaClient({}, {
      resolve: async () => ({ apiToken: new SecretString(`inert-token-${++credentialVersion}`) }),
    }, { send: sender });
    const input = { docId: 'AbCDeFGH', tableId: 'grid-pqRst-U', rowId: 'i-Meridian' };
    const first = await client.getRow().invoke(call, input);
    const second = await client.getRow().invoke(call, input);
    expect(tokens).toEqual(['Bearer inert-token-1', 'Bearer inert-token-2']);
    expect(first.kind).toBe('branch');
    if (first.kind !== 'branch') throw new Error('expected a terminal branch');
    expect(first.branch).toBe('providerRejected');
    expect(second.failure?.message).not.toContain('private sentinel');
  });
});

it.each([
  [200, 'RESPONSE_TOO_LARGE', 'invalidResponse'],
  [403, 'AUTHORIZATION', 'providerRejected'],
  [404, 'NOT_FOUND', 'notFound'],
  [429, 'RATE_LIMIT', 'retry'],
] as const)('classifies HTTP %s before an oversized response body', async (status, kind, branch) => {
  const client = new CodaClient({}, { resolve: async () => ({ apiToken: new SecretString('test-token') }) }, {
    send: async () => { throw new BodyTooLargeError(status, { 'retry-after': '2' }); },
  });
  const result = await client.getDoc().invoke(call, { docId: 'doc-1' });
  expect(result.failure?.kind).toBe(kind);
  expect(result.kind === 'retry' ? 'retry' : result.branch).toBe(branch);
  if (result.kind === 'retry') expect(result.retryAfterMs).toBe(2000);
});

it('retains the original row-only connection bindings', () => {
  const client = new CodaClient({}, { resolve: async () => ({apiToken: new SecretString('test-token')}) });
  const bindings = {listRows: () => client.listRows(), getRow: () => client.getRow()};
  const bound: Connection = newConnectionWithOperations(bindings, connection);
  expect(bound.operations).toBe(bindings);
  expect(bound.operations.getRow().definition().operation.operationId).toBe('getRow');
});
