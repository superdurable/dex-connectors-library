// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHmac, randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { QiniuClient } from '../../src/client.js';
import { newConnection, type Credentials } from '../../src/index.js';
import { ConnectionName, QiniuInspectionFlow } from '../../examples/basic/flow.js';

it('retries a provider 503 and persists the result through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer((request, response) => {
    const date = request.headers['x-qiniu-date'];
    const canonical = `GET /gateway/buckets\nHost: ${request.headers.host}\nX-Qiniu-Date: ${date}\n\n`;
    const signature = createHmac('sha1', credentials.secretKey.reveal()).update(canonical).digest('base64url') + '=';
    if (request.method !== 'GET' || request.url !== '/gateway/buckets' || typeof date !== 'string' ||
        request.headers.authorization !== `Qiniu ${credentials.accessKey.reveal()}:${signature}`) {
      response.writeHead(403).end(); return;
    }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify(['demo-images', 'archive-data']));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Qiniu fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-qiniu-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { accessKey: new SecretString('integration-access'), secretKey: new SecretString('integration-secret') };
  const provider = new QiniuClient({baseUrl: `http://127.0.0.1:${address.port}/gateway`}, {resolve: async () => credentials});
  const connection = newConnection(provider, { provider: 'qiniu', name: ConnectionName });
  const flow = new QiniuInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `qiniu-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, {});
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual({ buckets: ['demo-images', 'archive-data'] });
    expect(attempts).toBe(2);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
