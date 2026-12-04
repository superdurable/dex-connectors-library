// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import assert from 'node:assert/strict';
import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { DatadogClient, newConnection, type DeletedMonitor, type MetricsQuery, type Monitor } from '../../src/index.js';
import { ConnectionName, MetricsLookupFlow } from './flow.js';
import { CreateMonitorFlow, DeleteMonitorFlow, GetMonitorFlow, UpdateMonitorFlow } from './management.js';

/** Exercise the checked-in Flow through a real Dex Worker and Client. */
export async function verifyMetricsLookup(serverAddress: string): Promise<void> {
  let requestCount = 0;
  const calls: string[] = [];
  const payloads: unknown[] = [];
  const monitor = { id: 42, name: 'Dex test', type: 'metric alert', overall_state: 'OK' };
  const query = 'avg(last_5m):avg:system.cpu.user{*} > 90';
  const provider = createServer(async (request, response) => {
    assert.equal(request.headers['dd-api-key'], 'test-apikey');
    assert.equal(request.headers['dd-application-key'], 'test-applicationkey');
    const path = new URL(request.url!, 'http://localhost').pathname;
    if (path === '/api/v1/monitor' || path === '/api/v1/monitor/42') {
      const method = request.method ?? '';
      calls.push(method);
      const reply = (status: number, data: unknown) => response.writeHead(status, { 'Content-Type': 'application/json' }).end(JSON.stringify(data));
      if (method === 'GET') {
        reply(calls.filter(value => value === 'GET').length === 1 ? 503 : 200, monitor);
        return;
      }
      if (method === 'POST' || method === 'PUT') {
        const chunks: Buffer[] = [];
        for await (const chunk of request) chunks.push(Buffer.from(chunk));
        payloads.push(JSON.parse(Buffer.concat(chunks).toString()) as unknown);
        reply(200, method === 'POST' ? { id: 42 } : monitor);
        return;
      }
      assert.equal(method, 'DELETE');
      reply(200, { deleted_monitor_id: 42 });
      return;
    }
    assert.equal(path, '/api/v1/query');
    requestCount++;
    if (request.url?.includes('reject')) { response.writeHead(401).end('{}'); return; }
    if (requestCount === 1) { response.writeHead(429, { 'Retry-After': '1' }).end('{}'); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end('{"status":"ok","series":[{"metric":"system.cpu.user","pointlist":[[1761436800000,0.23]]}]}');
  });
  provider.listen(0, '127.0.0.1');
  await once(provider, 'listening');
  const address = provider.address();
  if (!address || typeof address === 'string') throw new Error('Datadog stand-in port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-datadog-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const providerClient = new DatadogClient({ baseUrl: `http://127.0.0.1:${address.port}` }, {
    resolve: async () => ({ apiKey: new SecretString('test-apikey'), applicationKey: new SecretString('test-applicationkey') }),
  });
  const connection = newConnection(providerClient, { provider: 'datadog', name: ConnectionName });
  const flow = new MetricsLookupFlow(connection);
  const create = new CreateMonitorFlow(connection);
  const lookup = new GetMonitorFlow(connection);
  const update = new UpdateMonitorFlow(connection);
  const deletion = new DeleteMonitorFlow(connection);
  const registry = new Registry([flow, create, lookup, update, deletion]);
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const input = { from: 1761436800, to: 1761440400, query: 'system.cpu.user{*}' };
    const successId = `datadog-success-${randomUUID()}`;
    await client.startFlow(flow, successId, input);
    const success = await client.waitForFlow(successId, 60_000);
    assert.equal(success.status, 'completed', success.errorMessage);
    assert.equal(success.singleOutput<MetricsQuery>().series?.[0]?.metric, 'system.cpu.user');
    const rejectedId = `datadog-rejected-${randomUUID()}`;
    await client.startFlow(flow, rejectedId, { ...input, query: 'reject' });
    const rejected = await client.waitForFlow(rejectedId, 60_000);
    assert.equal(rejected.status, 'failed');
    assert.match(rejected.errorMessage ?? '', /providerRejected/);
    assert.equal(requestCount, 3);
    const createId = `datadog-create-${randomUUID()}`;
    await client.startFlow(create, createId, { name: 'Dex test', query, message: 'Test monitor' });
    const created = await client.waitForFlow(createId, 25_000);
    assert.equal(created.status, 'completed', created.errorMessage);
    assert.equal(created.singleOutput<Monitor>().id, 42);

    const lookupId = `datadog-get-${randomUUID()}`;
    await client.startFlow(lookup, lookupId, { monitorId: 42 });
    const found = await client.waitForFlow(lookupId, 25_000);
    assert.equal(found.status, 'completed', found.errorMessage);
    assert.equal(found.singleOutput<Monitor>().name, 'Dex test');

    const updateId = `datadog-update-${randomUUID()}`;
    await client.startFlow(update, updateId, { monitorId: 42, message: '' });
    const updated = await client.waitForFlow(updateId, 25_000);
    assert.equal(updated.status, 'completed', updated.errorMessage);
    assert.equal(updated.singleOutput<Monitor>().id, 42);

    const deleteId = `datadog-delete-${randomUUID()}`;
    await client.startFlow(deletion, deleteId, { monitorId: 42 });
    const deleted = await client.waitForFlow(deleteId, 25_000);
    assert.equal(deleted.status, 'completed', deleted.errorMessage);
    assert.equal(deleted.singleOutput<DeletedMonitor>().monitorId, 42);
    assert.deepEqual(calls, ['POST', 'GET', 'GET', 'GET', 'PUT', 'DELETE']);
    assert.deepEqual(payloads, [{ name: 'Dex test', type: 'metric alert', query, message: 'Test monitor' }, { message: '' }]);
    console.log('Datadog metrics and monitor lifecycle verified through Dex.');
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => provider.close(() => resolve()));
  }
}

const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
if (!serverAddress) throw new Error('DEX_FLOW_SERVICE_ADDRESS is required for the integration check');
await verifyMetricsLookup(serverAddress);
