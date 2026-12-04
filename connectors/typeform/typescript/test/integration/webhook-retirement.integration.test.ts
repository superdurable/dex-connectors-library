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
import { TypeformClient } from '../../src/client.js';
import { newConnection } from '../../src/index.js';
import { ConnectionName, RetireWebhookFlow } from '../../examples/webhook-retirement/flow.js';

it('retries a webhook delete and lists remaining tags through a real Dex Worker', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const requests: string[] = [];
  const server = createServer((request, response) => {
    requests.push(`${request.method} ${request.url}`);
    if (request.headers.authorization !== 'Bearer test-access-token') {
      response.writeHead(401).end();
      return;
    }
    const hook = {
      id: 'hook123',
      form_id: 'form123',
      tag: 'retired',
      url: 'https://example.invalid/hook',
      enabled: false,
    };
    if (request.method === 'DELETE') {
      response.writeHead(requests.length === 2 ? 503 : 204).end();
      return;
    }
    response
      .writeHead(200, { 'Content-Type': 'application/json' })
      .end(JSON.stringify(request.url?.endsWith('/webhooks') ? { items: [{ ...hook, tag: 'keep' }] } : hook));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-typeform-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new TypeformClient(
    {},
    { resolve: async () => ({ accessToken: new SecretString('test-access-token') }) },
    {
      send: (request) =>
        sendProviderRequest({
          ...request,
          url: `http://127.0.0.1:${address.port}${new URL(request.url).pathname}${new URL(request.url).search}`,
          addressPolicy: 'privateNetworkHTTP',
        }),
    },
  );
  const flow = new RetireWebhookFlow(newConnection(provider, { provider: 'typeform', name: ConnectionName }));
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `typeform-retire-${randomUUID()}`;
    await client.startFlow(flow, flowId, { formId: 'form123', tag: 'retired' });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(['keep']);
    expect(requests).toEqual([
      'GET /forms/form123/webhooks/retired',
      'DELETE /forms/form123/webhooks/retired',
      'DELETE /forms/form123/webhooks/retired',
      'GET /forms/form123/webhooks',
    ]);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}, 90_000);
