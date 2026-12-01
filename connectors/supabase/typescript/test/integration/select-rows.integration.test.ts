// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { SupabaseClient } from '../../src/client.js';
import { newConnection, type DeleteRowOutput, type GetRowOutput, type SelectRowsOutput } from '../../src/index.js';
import { ConnectionName, SelectRowsFlow } from '../../examples/select-rows/flow/workflow.js';
import { RowLifecycleFlow, RowLookupFlow } from '../../examples/select-rows/flow/lifecycle.js';

it('selects a provider page through real Dex and fails an unwired rejection', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const requests: string[] = [];
  const row = { id: 1, external_key: 'test-row', name: 'Dex demo' };
  const updated = { ...row, name: 'Renamed' };
  const writes: unknown[] = [];
  const writePreferences: (string | string[] | undefined)[] = [];
  const server = createServer(async (request, response) => {
    requests.push(`${request.method} ${request.url}`);
    if (request.headers.apikey !== 'test-token') { response.writeHead(401).end(); return; }
    if (request.url?.includes('bad')) { response.writeHead(403).end('{}'); return; }
    const reply = (status: number, value: unknown) =>
      response.writeHead(status, { 'Content-Type': 'application/json' }).end(JSON.stringify(value));
    if (request.method === 'POST' || request.method === 'PATCH') {
      const chunks: Buffer[] = [];
      for await (const chunk of request) chunks.push(Buffer.from(chunk));
      writes.push(JSON.parse(Buffer.concat(chunks).toString()) as unknown);
      writePreferences.push(request.headers.prefer);
      if (request.method === 'POST') { reply(500, {}); return; }
      reply(200, [updated]); return;
    }
    if (request.method === 'DELETE') {
      writePreferences.push(request.headers.prefer);
      reply(200, [updated]); return;
    }
    reply(200, request.url?.includes('external_key=') ? [row] : [{ id: 1, name: 'Meridian' }]);
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Supabase fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-supabase-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new SupabaseClient({ baseUrl: `http://127.0.0.1:${address.port}/rest/v1` }, {
    resolve: async () => ({ apiKey: new SecretString('test-token') }),
  });
  const connection = newConnection(provider, { provider: 'supabase', name: ConnectionName });
  const flow = new SelectRowsFlow(connection);
  const lookup = new RowLookupFlow(connection);
  const lifecycle = new RowLifecycleFlow(connection);
  const registry = new Registry([flow, lookup, lifecycle]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const successId = `supabase-select-${randomUUID()}`;
    await client.startFlow(flow, successId, { table: 'projects', limit: 2 });
    const success = await client.waitForFlow(successId, 60_000);
    expect(success.status, success.errorMessage).toBe('completed');
    expect(success.singleOutput<SelectRowsOutput>().data).toEqual([{ id: 1, name: 'Meridian' }]);
    const rejectionId = `supabase-select-rejected-${randomUUID()}`;
    await client.startFlow(flow, rejectionId, { table: 'bad' });
    const rejected = await client.waitForFlow(rejectionId, 60_000);
    expect(rejected.status).toBe('failed');
    expect(rejected.errorMessage).toContain('providerRejected');
    const lookupId = `supabase-lookup-typescript-${randomUUID()}`;
    await client.startFlow(lookup, lookupId, { table: 'projects', column: 'external_key', value: 'test-row' });
    const lookupResult = await client.waitForFlow(lookupId, 25_000);
    expect(lookupResult.status, lookupResult.errorMessage).toBe('completed');
    expect(lookupResult.singleOutput<GetRowOutput>().data).toEqual(row);

    const lifecycleId = `supabase-lifecycle-typescript-${randomUUID()}`;
    await client.startFlow(lifecycle, lifecycleId, { table: 'projects', uniqueValue: 'test-row', updatedName: 'Renamed' });
    const lifecycleResult = await client.waitForFlow(lifecycleId, 25_000);
    expect(lifecycleResult.status, lifecycleResult.errorMessage).toBe('completed');
    expect(lifecycleResult.singleOutput<DeleteRowOutput>().data).toEqual([updated]);
    expect(writes).toEqual([{ external_key: 'test-row', name: 'Dex demo' }, { name: 'Renamed' }]);
    expect(writePreferences).toEqual(['return=representation', 'return=representation', 'return=representation']);
    expect(requests).toEqual([
      'GET /rest/v1/projects?limit=2&select=%2A',
      'GET /rest/v1/bad?limit=100&select=%2A',
      'GET /rest/v1/projects?external_key=eq.test-row&limit=1&select=%2A',
      'POST /rest/v1/projects',
      'GET /rest/v1/projects?external_key=eq.test-row&limit=1&select=%2A',
      'PATCH /rest/v1/projects?external_key=eq.test-row',
      'DELETE /rest/v1/projects?external_key=eq.test-row',
    ]);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 90_000);
