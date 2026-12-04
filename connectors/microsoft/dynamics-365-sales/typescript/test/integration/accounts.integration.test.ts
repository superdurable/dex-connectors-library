// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString, StaticCredentialProvider } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { MicrosoftDynamics365SalesClient, newConnection, type Account, type AccountDeletion, type Accounts } from '../../src/index.js';
import {
  CreateAccountFlow, DeleteAccountFlow, GetAccountFlow, ListAccountsFlow, UpdateAccountFlow,
} from '../../examples/contact-lookup/accounts.js';
import { ConnectionName } from '../../examples/contact-lookup/flow.js';

it('confirms a conditional create after retry and verifies all account Flows', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const accounts = new Map<string, string>();
  const calls: string[] = [];
  const reference = { provider: 'microsoft-dynamics-365-sales', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { clientSecret: new SecretString('test-client-secret') }]]);
  const provider = new MicrosoftDynamics365SalesClient({
    environmentUrl: 'http://127.0.0.1:12345',
    tenantId: '11111111-1111-4111-8111-111111111111',
    clientId: '22222222-2222-4222-8222-222222222222',
  }, credentials, {
    tokenEndpoint: 'http://127.0.0.1:12345/token',
    send: async request => {
      const url = new URL(request.url);
      const reply = (status: number, value?: object) => ({ status, headers: {}, body: Buffer.from(value ? JSON.stringify(value) : '') });
      if (url.pathname === '/token') {
        expect(request.method).toBe('POST');
        return reply(200, { access_token: 'test-access-token', token_type: 'Bearer' });
      }
      expect(request.headers?.Authorization).toBe('Bearer test-access-token');
      expect(request.headers?.['OData-Version']).toBe('4.0');
      if (url.pathname === '/api/data/v9.2/accounts') {
        expect(request.method).toBe('GET');
        expect(url.searchParams.get('$top')).toBe('2');
        calls.push('list');
        return reply(200, { value: [...accounts].map(([accountid, name]) => ({ accountid, name })) });
      }
      const identifier = /^\/api\/data\/v9\.2\/accounts\(([0-9a-f-]+)\)$/.exec(url.pathname)?.[1];
      if (!identifier) throw new Error('expected an account key');
      if (request.method === 'GET') {
        expect(url.searchParams.get('$select')).toBe('accountid,name');
        calls.push('read');
        return reply(200, { accountid: identifier, name: accounts.get(identifier) });
      }
      if (request.method === 'DELETE') {
        calls.push('delete');
        expect(accounts.get(identifier)).toBe('Renamed');
        accounts.delete(identifier);
        return reply(204);
      }
      expect(request.method).toBe('PATCH');
      const { name } = JSON.parse(Buffer.from(request.body ?? []).toString());
      if (request.headers?.['If-None-Match'] === '*') {
        calls.push('create');
        expect(name).toBe('Example');
        if (calls.length === 1) {
          accounts.set(identifier, name);
          return reply(500);
        }
        expect(accounts.get(identifier)).toBe(name);
        expect(accounts.size).toBe(1);
        return reply(412);
      }
      expect(request.headers?.['If-Match']).toBe('*');
      expect(accounts.get(identifier)).toBe('Example');
      calls.push('update');
      accounts.set(identifier, name);
      return reply(204);
    },
  });
  const connection = newConnection(provider, reference);
  const create = new CreateAccountFlow(connection);
  const list = new ListAccountsFlow(connection);
  const get = new GetAccountFlow(connection);
  const update = new UpdateAccountFlow(connection);
  const remove = new DeleteAccountFlow(connection);
  const registry = new Registry([create, list, get, update, remove]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-dynamics-accounts-'));
  const cache = openBlobCache({ directory, maxBytes: 1 << 24 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const created = (await run(create, { name: ' Example ' })).singleOutput<Account>();
    const listed = (await run(list, { top: 2 })).singleOutput<Accounts>();
    const found = (await run(get, { accountId: created.accountId })).singleOutput<Account>();
    const changed = (await run(update, { accountId: created.accountId, name: 'Renamed' })).singleOutput<Account>();
    const deleted = (await run(remove, { accountId: created.accountId })).singleOutput<AccountDeletion>();
    expect(listed.accounts).toEqual([created]);
    expect(found).toEqual(created);
    expect(changed).toEqual({ accountId: created.accountId, name: 'Renamed' });
    expect(deleted.deleted).toBe(true);
    expect(accounts.size).toBe(0);
    expect(calls).toEqual(['create', 'create', 'read', 'list', 'read', 'update', 'delete']);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function run<Input>(flow: Flow<Input>, input: Input) {
    const flowId = `dynamics-sales-ts-${randomUUID()}`;
    await client.startFlow(flow, flowId, input);
    const result = await client.waitForFlow(flowId, 45_000);
    expect(result.status, result.errorMessage).toBe('completed');
    return result;
  }
}, 120_000);
