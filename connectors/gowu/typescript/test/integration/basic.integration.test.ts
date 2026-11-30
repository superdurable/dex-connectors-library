// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { BodyTooLargeError } from '@superdurable/connectors-sdk/providerhttp';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { GowuClient, newConnection, type Credentials } from '@superdurable/connector-gowu';
import { ConnectionName, GowuInspectionFlow } from '../../examples/basic/flow.js';

it('retries a provider 503 and persists the result through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const paths: Array<string | undefined> = [];
  const server = createServer((request, response) => {
    paths.push(request.url);
    if (paths.length === 1) { response.writeHead(503).end('x'.repeat(257)); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end("{\"appKey\":\"REDACTED_GOWU_APP_KEY\",\"remark\":\"Example integration\",\"apiCallCount\":42}");
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Gowu fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-gowu-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { appKey: 'REDACTED_GOWU_APP_KEY', appSecret: new SecretString('REDACTED_GOWU_SECRET') };
  const provider = new GowuClient({ baseUrl: 'https://api.gowu.net/example/', maxResponseBytes: 256 }, { resolve: async () => credentials }, { send: async request => {
    const target = new URL(request.url);
    const reply = await fetch(`http://127.0.0.1:${address.port}${target.pathname}${target.search}`, { method: request.method, headers: request.headers, body: request.body ? Buffer.from(request.body) : undefined });
    const headers = Object.fromEntries(reply.headers);
    const body = new Uint8Array(await reply.arrayBuffer());
    if (body.byteLength > request.maxResponseBytes) throw new BodyTooLargeError(reply.status, headers);
    return { status: reply.status, headers, body };
  } });
  const connection = newConnection(provider, { provider: 'gowu', name: ConnectionName });
  const flow = new GowuInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `gowu-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, {});
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual({ remark: 'Example integration', apiCallCount: 42 });
    expect(paths).toEqual(['/example/v1/access-clients/me', '/example/v1/access-clients/me']);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
