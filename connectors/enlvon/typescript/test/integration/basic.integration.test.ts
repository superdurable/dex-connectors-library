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
import { sendProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { expect, it } from 'vitest';
import { EnlvonClient } from '../../src/client.js';
import { newConnection, type Credentials } from '../../src/index.js';
import { ConnectionName, EnlvonInspectionFlow } from '../../examples/basic/flow.js';

it('retries a provider 503 and persists the result through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer((_request, response) => {
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({ count: 1, results: [{ '标题': '政策 A', '日期': '2026-01-01', '来源': attempts === 3 ? 'enl_integrationKey' : 'ndrc', '原文链接': 'https://www.ndrc.gov.cn/example' }] }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Enlvon fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-enlvon-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { apiKey: new SecretString('enl_integrationKey') };
  const provider = new EnlvonClient({}, { resolve: async () => credentials }, {
    send: request => {
      const { pathname, search } = new URL(request.url);
      return sendProviderRequest({ ...request, url: `http://127.0.0.1:${address.port}${pathname}${search}`, addressPolicy: 'privateNetworkHTTP' });
    },
  });
  const connection = newConnection(provider, { provider: 'enlvon', name: ConnectionName });
  const flow = new EnlvonInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `enlvon-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { query: '分时电价', topK: 1 });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual({ policies: [{ title: '政策 A', date: '2026-01-01', source: 'ndrc', originalURL: 'https://www.ndrc.gov.cn/example' }] });
    expect(attempts).toBe(2);

    const rejectedId = `enlvon-reflected-${randomUUID()}`;
    await client.startFlow(flow, rejectedId, { query: '分时电价', topK: 1 });
    const rejected = await client.waitForFlow(rejectedId, 60_000);
    expect(rejected.status).toBe('failed');
    expect(rejected.errorMessage).toContain('defect');
    expect(rejected.errorMessage).not.toContain('enl_integrationKey');
    expect(attempts).toBe(3);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
