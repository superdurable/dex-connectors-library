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
import { SegmentClient } from '../../src/client.js';
import { newConnection, type SourceProfile, type Credentials, type SourcePage, type DeletedSource } from '../../src/index.js';
import { ConnectionName, SourceInspectionFlow } from '../../examples/source-inspection/flow.js';
import { SourceLifecycleFlow, SourceListingFlow } from '../../examples/source-inspection/lifecycle.js';

it('retries a provider 503 and persists the source through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const sourceId = 'source123';
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Bearer sample-segment-api-key') { response.writeHead(401).end(); return; }
    if (request.url !== `/api/sources/${encodeURIComponent(sourceId)}`) { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({
      data: { source: { id: sourceId, slug: 'my-source', name: 'My Source' } },
    }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Segment fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-segment-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { apiKey: new SecretString('sample-segment-api-key') };
  const provider = new SegmentClient({ baseUrl: `http://127.0.0.1:${address.port}/api` }, {
    resolve: async () => credentials,
  });
  const connection = newConnection(provider, { provider: 'segment', name: ConnectionName });
  const flow = new SourceInspectionFlow(connection);
  const managementRequests: { method: string; body: unknown }[] = [];
  const source = { id: sourceId, slug: 'my-source', name: 'My Source', writeKeys: ['synthetic-secret'] };
  const management = new SegmentClient({}, { resolve: async () => credentials }, {
    async send(request) {
      expect(request.headers?.Authorization).toBe('Bearer sample-segment-api-key');
      const url = new URL(request.url);
      managementRequests.push({ method: request.method, body: request.body && JSON.parse(Buffer.from(request.body).toString()) });
      const reply = (status: number, data: unknown) => ({ status, headers: {}, body: Buffer.from(JSON.stringify({ data })) });
      if (request.method === 'GET') {
        expect(url.pathname + url.search).toBe('/sources?pagination.count=2&pagination.cursor=previous%2Bpage%3D%3D');
        return reply(200, { sources: [source], pagination: { current: 'next==', totalEntries: 1 } });
      }
      if (request.method === 'POST') {
        expect(url.pathname).toBe('/sources');
        return managementRequests.length === 2 ? reply(503, {}) : reply(201, { source });
      }
      expect(url.pathname).toBe('/sources/source123');
      if (request.method === 'PATCH') return reply(200, { source: { ...source, name: 'Renamed' } });
      expect(request.method).toBe('DELETE');
      return reply(200, { status: 'SUCCESS' });
    },
  });
  const managementConnection = newConnection(management, { provider: 'segment', name: ConnectionName });
  const listing = new SourceListingFlow(managementConnection);
  const lifecycle = new SourceLifecycleFlow(managementConnection);
  const registry = new Registry([flow, listing, lifecycle]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `segment-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { sourceId });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<SourceProfile>().id).toBe(sourceId);
    expect(result.singleOutput<SourceProfile>().slug).toBe('my-source');
    expect(result.singleOutput<SourceProfile>().name).toBe('My Source');
    expect(attempts).toBe(2);

    const listingId = `segment-typescript-listing-${randomUUID()}`;
    await client.startFlow(listing, listingId, { count: 2, cursor: 'previous+page==' });
    const listed = await client.waitForFlow(listingId, 60_000);
    expect(listed.status, listed.errorMessage).toBe('completed');
    expect(listed.singleOutput<SourcePage>()).toEqual({
      sources: [{ id: sourceId, slug: 'my-source', name: 'My Source' }], currentCursor: 'next==', totalEntries: 1,
    });

    const lifecycleId = `segment-typescript-lifecycle-${randomUUID()}`;
    await client.startFlow(lifecycle, lifecycleId, { slug: 'my-source', metadataId: 'test-meta', name: 'Renamed' });
    const completed = await client.waitForFlow(lifecycleId, 60_000);
    expect(completed.status, completed.errorMessage).toBe('completed');
    expect(completed.singleOutput<DeletedSource>()).toEqual({ sourceId });
    const create = { slug: 'my-source', metadataId: 'test-meta', enabled: false };
    expect(managementRequests).toEqual([
      { method: 'GET', body: undefined }, { method: 'POST', body: create }, { method: 'POST', body: create },
      { method: 'PATCH', body: { name: 'Renamed' } }, { method: 'DELETE', body: undefined },
    ]);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
