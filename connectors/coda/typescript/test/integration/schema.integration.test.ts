// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer, type Server } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { CodaClient, newConnection, type ColumnsPage } from '../../src/index.js';
import { ConnectionName, TableSchemaFlow } from '../../examples/schema-discovery/flow.js';

it('discovers column metadata, retries a transient failure and completes empty pages', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const paths: string[] = [];
  const docs = '/apis/v1/docs';
  const doc = docs + '/doc-1';
  const table = doc + '/tables/grid-1';
  const responses = new Map<string, unknown>([
    [docs + '?limit=1', { items: [{ id: 'doc-1', name: 'Workspace' }] }],
    [doc, { id: 'doc-1', name: 'Workspace' }],
    [doc + '/tables?limit=1', { items: [{ id: 'grid-1', name: 'Tasks' }] }],
    [table, { id: 'grid-1', name: 'Tasks' }],
    [table + '/columns', { items: [{ id: 'c-1', name: 'Due' }], nextPageToken: 'more' }],
    [docs + '?pageToken=empty', { items: [] }],
    [docs + '?pageToken=no-tables', { items: [{ id: 'empty-doc', name: 'Empty' }] }],
    [docs + '/empty-doc', { id: 'empty-doc', name: 'Empty' }],
    [docs + '/empty-doc/tables?limit=1', { items: [] }],
  ]);
  const server = createServer((request, response) => {
    const path = request.url ?? '';
    paths.push(path);
    if (request.headers.authorization !== 'Bearer test-token') { response.writeHead(401).end(); return; }
    if (request.method !== 'GET' || !responses.has(path)) { response.writeHead(404).end(); return; }
    if (paths.length === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify(responses.get(path)));
  });
  const port = await bindFixturePort(server);
  const directory = await mkdtemp(join(tmpdir(), 'dex-coda-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new CodaClient({ baseUrl: `http://127.0.0.1:${port}/apis/v1` }, {
    resolve: async () => ({ apiToken: new SecretString('test-token') }),
  });
  const flow = new TableSchemaFlow(newConnection(provider, { provider: 'coda', name: ConnectionName }));
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    for (const [input,expected] of [
      [{limit:1}, {items:[{id:'c-1',name:'Due'}],nextPageToken:'more'}],
      [{pageToken:'empty'}, {items:[],nextPageToken:''}],
      [{pageToken:'no-tables'}, {items:[],nextPageToken:''}],
    ] as const) {
      const flowId = 'coda-schema-' + randomUUID();
      await client.startFlow(flow, flowId, input);
      const result = await client.waitForFlow(flowId, 45_000);
      expect(result.status, result.errorMessage).toBe('completed');
      expect(result.singleOutput<ColumnsPage>()).toEqual(expected);
    }
    expect(paths).toEqual([docs + '?limit=1', ...responses.keys()]);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 90_000);

async function bindFixturePort(server: Server): Promise<number> {
  await new Promise<void>((resolve, reject) => {
    server.once('error', reject);
    server.listen(0, '127.0.0.1', () => {
      server.off('error', reject);
      resolve();
    });
  });
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Coda fixture has no TCP port');
  return address.port;
}
