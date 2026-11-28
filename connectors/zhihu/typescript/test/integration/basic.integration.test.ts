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
import { ZhihuClient } from '../../src/client.js';
import { newConnection } from '../../src/index.js';
import { ConnectionName, ZhihuInspectionFlow } from '../../examples/basic/flow.js';

it('retries one 503 and persists the provider result through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let requests = 0;
  const page = { code: 0, data: [{ APIID: "knowledge", APIName: "Knowledge Base", TotalQuota: 500, TotalUsed: 12, RemainingQuota: 488 }] };
  const server = createServer((request, response) => {
    requests++;
    expect(request.method).toBe('GET');
    expect(request.url).toBe('/api/v1/quota');
    expect(request.headers.authorization).toBe('Bearer secretTestToken');
    expect(request.headers['x-request-timestamp']).toMatch(/^\d+$/);
    if (requests === 1) { response.writeHead(503, { 'Retry-After': '1' }).end('x'.repeat(1024)); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify(page));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Zhihu fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-zhihu-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new ZhihuClient(
    { baseUrl: `http://127.0.0.1:${address.port}`, maxResponseBytes: 512 },
    { resolve: async () => ({ accessSecret: new SecretString('secretTestToken') }) },
  );
  const connection = newConnection(provider, { provider: 'zhihu', name: ConnectionName });
  const flow = new ZhihuInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `zhihu-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, {});
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual({ quotas: [{ apiId: "knowledge", apiName: "Knowledge Base", totalQuota: 500, totalUsed: 12, remainingQuota: 488 }] });
    expect(requests).toBe(2);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
