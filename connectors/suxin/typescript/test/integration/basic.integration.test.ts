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
import { SuxinClient } from '@superdurable/connector-suxin';
import { newConnection, type Credentials } from '@superdurable/connector-suxin';
import { ConnectionName, SuxinInspectionFlow } from '../../examples/basic/flow.js';

it('retries a provider 503 and persists the result through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer((_request, response) => {
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; } if (attempts === 2) { response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({ success: true, data: { accessToken: 'synthetic-token', userId: '123456' } })); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({ success: true, data: [{ orgId: '1001', name: 'Example Organization', entityType: 'COMPANY', certifyStatus: 'VERIFIED' }] }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Suxin fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-suxin-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { apiKey: new SecretString('sk_test_123'), appId: new SecretString('app_test_123') };
  const providerURLs: string[] = [];
  const provider = new SuxinClient({ baseUrl: 'https://pc.suxin365.com/' }, { resolve: async () => credentials }, {
    send: async request => {
      providerURLs.push(request.url);
      const reply = await fetch(`http://127.0.0.1:${address.port}`, {
        method: request.method, headers: request.headers, body: request.body ? Buffer.from(request.body) : undefined,
      });
      return { status: reply.status, headers: Object.fromEntries(reply.headers), body: new Uint8Array(await reply.arrayBuffer()) };
    },
  });
  const connection = newConnection(provider, { provider: 'suxin', name: ConnectionName });
  const flow = new SuxinInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `suxin-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, {});
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual({ organizations: [{ id: '1001', name: 'Example Organization', entityType: 'COMPANY', certifyStatus: 'VERIFIED' }] });
    expect(providerURLs).toEqual([
      'https://pc.suxin365.com/api/v1/auth/token',
      'https://pc.suxin365.com/api/v1/auth/token',
      'https://pc.suxin365.com/api/v1/org/list?userId=123456',
    ]);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
