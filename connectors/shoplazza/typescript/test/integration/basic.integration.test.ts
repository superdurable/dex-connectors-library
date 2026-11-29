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
import { ShoplazzaClient } from '../../src/client.js';
import { exactIntegerJSONCodec, newConnection, type GetShopOutput, type Credentials } from '../../src/index.js';
import { ConnectionName, ShoplazzaInspectionFlow } from '../../examples/basic/flow.js';

it('retries a provider 503 and persists the result through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer((_request, response) => {
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    const name = attempts === 3 ? 'echo-test-shoplazza-token' : 'Sample Shop';
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(
      `{"code":"0","data":{"id":9223372036854775807,"name":"${name}","domain":"sample.example","currency":"USD","email":"private@example.com"}}`,
    );
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Shoplazza fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-shoplazza-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { accessToken: new SecretString('test-shoplazza-token') };
  const provider = new ShoplazzaClient({ shopDomain: 'example.myshoplaza.com' }, { resolve: async () => credentials }, { send: async request => {
    const target = new URL(request.url);
    const reply = await fetch(`http://127.0.0.1:${address.port}${target.pathname}${target.search}`, { method: request.method, headers: request.headers, body: request.body ? Buffer.from(request.body) : undefined });
    return { status: reply.status, headers: Object.fromEntries(reply.headers), body: new Uint8Array(await reply.arrayBuffer()) };
  } });
  const connection = newConnection(provider, { provider: 'shoplazza', name: ConnectionName });
  const flow = new ShoplazzaInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `shoplazza-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, {});
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    const shop = result.singleOutput(exactIntegerJSONCodec<GetShopOutput>());
    expect(JSON.stringify(shop.id)).toBe('9223372036854775807');
    expect(shop).toMatchObject({ name: 'Sample Shop', domain: 'sample.example', currency: 'USD' });
    expect(attempts).toBe(2);
    const echoId = `shoplazza-echo-${randomUUID()}`;
    await client.startFlow(flow, echoId, {});
    const rejected = await client.waitForFlow(echoId, 60_000);
    expect(rejected.status).toBe('failed');
    expect(rejected.errorMessage ?? '').not.toContain('test-shoplazza-token');
    expect(attempts).toBe(3);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
