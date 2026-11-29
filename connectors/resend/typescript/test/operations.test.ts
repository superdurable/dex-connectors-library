// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newConnectionWithOperations } from '../src/connection.js';
import { GeneratedMock } from '../src/mock.js';
import { describe, expect, it } from 'vitest';
import { ReauthorizationRequiredError, SecretString, type Call } from '@superdurable/connectors-sdk';
import { ConnectionNotSelectedError, CredentialBrokerRejectedError, CredentialBrokerUnavailableError, ObjectNotFoundError } from '@superdurable/connectors-sdk/projectconfig';
import { ResendClient } from '../src/client.js';
import { CredentialMaterialError } from '../src/generated/models.js';

const call = { id: 'test-call', idempotencyKey: 'test-call', context: {} } as Call;
const emailInput = { from: 'Acme <hello@example.test>', to: ['reader@example.test'], subject: 'Welcome', html: '<p>Hello</p>' };

function clientWith(send: NonNullable<NonNullable<ConstructorParameters<typeof ResendClient>[2]>['send']>, key = 'test-secret-token') {
  return new ResendClient({ baseUrl: 'http://127.0.0.1' }, { resolve: async () => ({ apiKey: new SecretString(key) }) }, { send });
}

describe('Resend request boundaries', () => {
  it('rejects non-scalar and non-finite contact property updates before sending', async () => {
    let requests = 0;
    const client = clientWith(async () => {
      requests++;
      throw new Error('unexpected provider request');
    });
    for (const fallbackValue of [new Date(0), { toJSON: () => 'coerced' }, NaN, Infinity]) {
      const result = await client.updateContactProperty().invoke(call, { id: 'property', fallbackValue });
      expect(result).toMatchObject({ kind: 'branch', branch: 'defect', failure: { kind: 'VALIDATION' } });
    }
    expect(requests).toBe(0);
  });

  it('sends only the Go-defined email fields', async () => {
    let body: unknown;
    const client = clientWith(async request => {
      body = JSON.parse(Buffer.from(request.body ?? []).toString('utf8')) as unknown;
      return { status: 200, headers: {}, body: Buffer.from('{"id":"mail"}') };
    });
    const inputWithExtra = { ...emailInput, bcc: ['hidden@example.test'], reply_to: 'reply@example.test' };
    await client.sendEmail().invoke(call, inputWithExtra);
    expect(body).toEqual(emailInput);
  });

  it('escapes a provider ID like Go url.PathEscape', async () => {
    let path = '';
    const client = clientWith(async request => {
      path = new URL(request.url).pathname;
      return { status: 200, headers: {}, body: Buffer.from('{"id":"mail"}') };
    });
    const result = await client.getEmail().invoke(call, { id: "a!cé$&+,:=@/" });
    expect(result.kind).toBe('branch');
    expect(path).toBe('/emails/a%21c%C3%A9$&+%2C:=@%2F');
  });

  it('classifies missing credentials as a terminal defect without calling the provider', async () => {
    let requests = 0;
    const client = clientWith(async () => { requests++; throw new Error('unexpected request'); }, ' ');
    const result = await client.sendEmail().invoke(call, emailInput);
    expect(result.kind).toBe('branch');
    if (result.kind === 'branch') { expect(result.branch).toBe('defect'); expect(result.failure?.kind).toBe('AUTHENTICATION'); }
    expect(requests).toBe(0);
  });

  it('retries only transient credential resolve failures', async () => {
    for (const [error, kind] of [
      [new Error('connection is not configured'), 'retry'], [new CredentialBrokerUnavailableError(), 'retry'], [new RangeError('unlisted'), 'retry'],
      [new ReauthorizationRequiredError(), 'branch'], [new ObjectNotFoundError(), 'branch'], [new ConnectionNotSelectedError(), 'branch'],
      [new CredentialBrokerRejectedError(), 'branch'], [new TypeError('fetch failed'), 'retry'],
      [new CredentialMaterialError('credential api_key is required'), 'branch'], [new TypeError('project credential decoding failed'), 'branch'],
    ] as const) {
      const client = new ResendClient({ baseUrl: 'http://127.0.0.1' }, { resolve: async () => { throw error; } }, { send: async () => { throw new Error('unexpected request'); } });
      const sent = await client.sendEmail().invoke(call, emailInput);
      expect(sent.kind, error.name).toBe(kind);
      if (sent.kind === 'branch') expect(sent.branch).toBe('defect');
      expect((await client.getEmail().invoke(call, { id: 'mail' })).kind, error.name).toBe(kind);
    }
  });

  it.each([
    [409, '{"name":"invalid_idempotent_request"}', 'retry'],
    [425, '{}', 'retry'],
    [200, '{}', 'retry'],
    [422, '{"name":"validation_error"}', 'providerRejected'],
  ])('classifies sendEmail HTTP %i as %s', async (status, body, expected) => {
    const client = clientWith(async () => ({ status, headers: {}, body: Buffer.from(body) }));
    const result = await client.sendEmail().invoke(call, emailInput);
    expect(result.kind === 'branch' ? result.branch : result.kind).toBe(expected);
  });

  it('retries a refused connection with the same call ID', async () => {
    const keys: string[] = [];
    const client = clientWith(async request => { keys.push(request.headers?.['Idempotency-Key'] ?? ''); throw new Error('connection refused'); });
    const result = await client.sendEmail().invoke(call, emailInput);
    expect(result.kind).toBe('retry');
    if (result.kind === 'retry') expect(result.failure.kind).toBe('AVAILABILITY');
    expect(keys).toEqual(['test-call']);
  });
});


it('binds applications implementing only the original email pair', () => {
  const mock = new GeneratedMock('resend');
  const emailPair = { sendEmail: () => mock.sendEmail(), getEmail: () => mock.getEmail() };
  const bound = newConnectionWithOperations(emailPair, { provider: 'resend', name: 'resend' });
  expect(bound.operations.sendEmail()).toBe(mock.sendEmail());
  expect(bound.operations.getEmail()).toBe(mock.getEmail());
});

it('rejects malformed list inputs before sending a provider request', async () => {
  let requests = 0;
  const client = clientWith(async () => {
    requests++;
    throw new Error('unexpected Resend request');
  });
  type Input = Parameters<ReturnType<ResendClient['listAutomations']>['invoke']>[1];
  for (const malformed of [[], 'page', { status: 0 }]) {
    const outcome = await client.listAutomations().invoke(call, malformed as unknown as Input);
    expect(outcome).toMatchObject({ kind: 'branch', branch: 'defect', failure: { kind: 'VALIDATION' } });
  }
  expect(requests).toBe(0);
});
