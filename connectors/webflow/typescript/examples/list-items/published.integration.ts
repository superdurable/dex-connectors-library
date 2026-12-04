// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import assert from 'node:assert/strict';
import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { SecretString, StaticCredentialProvider } from '@superdurable/connectors-sdk';
import { newConnection, WebflowClient } from '@superdurable/connector-webflow';
import { ConnectionName, PublishedItemFlow } from './published.js';

/** Exercise both published-content queries and an empty page through a real Dex Worker. */
export async function verifyPublishedItemFlow(serverAddress: string): Promise<void> {
  const reference = { provider: 'webflow', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { siteToken: new SecretString('test-token') }]]);
  const collection = 'a'.repeat(24);
  const item = 'b'.repeat(24);
  const path = `/v2/collections/${collection}/items`;
  const requests: string[] = [];
  const provider = new WebflowClient({}, credentials, {
    async send(request) {
      assert.equal(request.headers?.Authorization, 'Bearer test-token');
      const url = new URL(request.url);
      requests.push(url.pathname + url.search);
      if (requests.length === 1) return { status: 503, headers: {}, body: Buffer.alloc(0) };
      const response = url.pathname === path + '/live'
        ? { items: url.searchParams.has('offset') ? [] : [{ id: item }] }
        : { id: item, fieldData: { name: 'Published title' } };
      return { status: 200, headers: {}, body: Buffer.from(JSON.stringify(response)) };
    },
  });
  const flow = new PublishedItemFlow(newConnection(provider, reference));
  const directory = await mkdtemp(join(tmpdir(), 'dex-webflow-integration-'));
  const blobCache = openBlobCache({ directory, maxBytes: 1 << 30 });
  const registry = new Registry([flow]);
  const worker = new Worker(registry, blobCache, { serverAddress });
  const client = new Client(registry, blobCache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 10_000 });
    for (const offset of [0, 1]) {
      const flowId = `webflow-published-${randomUUID()}`;
      await client.startFlow(flow, flowId, { collectionId: collection, limit: 1, offset });
      const result = await client.waitForFlow(flowId, 30_000);
      assert.equal(result.status, 'completed', result.errorMessage);
      const expected = offset ? null : { id: item, fieldData: { name: 'Published title' } };
      assert.deepEqual(result.singleOutput<{ data: unknown }>().data, expected);
    }
    assert.deepEqual(requests, [path + '/live?limit=1', path + '/live?limit=1', path + '/' + item + '/live', path + '/live?limit=1&offset=1']);
  } finally { await client.close(); await worker.close(); blobCache.close(); await rm(directory, { recursive: true, force: true }); }
}

if (process.argv[1]?.endsWith('/published.integration.ts')) verifyPublishedItemFlow(process.env.DEX_FLOW_SERVICE_ADDRESS || '127.0.0.1:8801').catch(error => { console.error(error); process.exitCode = 1; });
