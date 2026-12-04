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
import { PgyerClient } from '../../src/client.js';
import { newConnection } from '../../src/index.js';
import { ConnectionName, PgyerInspectionFlow } from '../../examples/basic/flow.js';

it('retries one 503 and persists the provider result through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let requests = 0;
  const bodies = [{"code": 0, "message": "", "data": [{"appKey": "x1y2z3", "buildKey": "a1b2c3d4e5f6", "buildName": "Example App", "buildType": 2, "buildVersion": null, "buildCreated": "2025-01-01 10:00:00", "buildIdentifier": "com.example.app"}]}];
  const server = createServer((request, response) => {
    requests++;
    if (requests === 1) { response.writeHead(503).end(); return; }
    const selected = bodies[0];
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify(selected));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Pgyer fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-pgyer-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new PgyerClient({ baseUrl: 'https://upload-proxy.example.test/pgyer' }, { resolve: async () => ({ apiKey: new SecretString('secretKey') }) }, {

    send: async request => {
      expect(request.url).toBe('https://upload-proxy.example.test/pgyer/apiv2/app/listMy');
      const reply = await fetch(`http://127.0.0.1:${address.port}${new URL(request.url).pathname}`, { method: request.method, headers: request.headers, body: request.body ? Buffer.from(request.body) : undefined });
      return { status: reply.status, headers: Object.fromEntries(reply.headers), body: new Uint8Array(await reply.arrayBuffer()) };
    },
  });
  const connection = newConnection(provider, { provider: 'pgyer', name: ConnectionName });
  const flow = new PgyerInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `pgyer-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, {"page": 2});
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual({"apps": [{"appKey": "x1y2z3", "buildKey": "a1b2c3d4e5f6", "buildType": 2, "createdAt": "2025-01-01 10:00:00", "name": "Example App", "version": ""}]});
    expect(requests).toBe(2);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
