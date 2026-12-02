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
import { VercelClient } from '../../src/client.js';
import { exactIntegerJSONCodec, newConnection, type Deployment } from '../../src/index.js';
import { ConnectionName, VercelLookupFlow } from '../../examples/vercel-lookup/flow/workflow.js';

it('runs the checked-in lookup through Dex and fails an unwired rejection', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const requests: string[] = [];
  const server = createServer((request, response) => {
    requests.push(`${request.method} ${request.url}`);
    if (request.headers.authorization !== 'Bearer test-accesstoken') { response.writeHead(401).end(); return; }
    if (request.url?.includes('denied')) { response.writeHead(403).end('{}'); return; }
    if (request.method !== 'GET' || !request.url?.startsWith('/v13/deployments/')) { response.writeHead(404).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end('{"uid":"dpl_meridian1","name":"meridian-web","url":"meridian-web.vercel.app","readyState":"READY","created":9007199254740993}');
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('fixture address unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-vercel-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new VercelClient({ baseUrl: `http://127.0.0.1:${address.port}` }, { resolve: async () => ({ accessToken: new SecretString('test-accesstoken') }) });
  const flow = new VercelLookupFlow(newConnection(provider, { provider: 'vercel', name: ConnectionName }));
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const successId = `vercel-found-${randomUUID()}`;
    await client.startFlow(flow, successId, { idOrUrl: 'dpl_meridian1' });
    const success = await client.waitForFlow(successId, 60_000);
    expect(success.status, success.errorMessage).toBe('completed');
    const deployment = success.singleOutput(exactIntegerJSONCodec<Deployment>());
    expect(deployment.uid).toBe('dpl_meridian1');
    expect(JSON.stringify(deployment.created)).toBe('9007199254740993');
    const rejectionId = `vercel-rejected-${randomUUID()}`;
    await client.startFlow(flow, rejectionId, { idOrUrl: 'denied' });
    const rejected = await client.waitForFlow(rejectionId, 60_000);
    expect(rejected.status).toBe('failed');
    expect(rejected.errorMessage).toContain('providerRejected');
    expect(requests).toHaveLength(2);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 90_000);
