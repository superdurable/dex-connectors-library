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
import { EasyapiClient } from '../../src/client.js';
import {
  newConnection,
  exactIntegerJSONCodec,
  parseExactIntegerJSON,
  type ShopResult,
  type Credentials,
} from '../../src/index.js';
import { ConnectionName, EasyapiInspectionFlow } from '../../examples/basic/flow.js';

it('retries a provider 503 and persists the result through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer((request, response) => {
    const uri = new URL(request.url ?? '', 'http://127.0.0.1');
    if (
      uri.pathname !== '/shop/query' ||
      uri.searchParams.get('appKey') !== 'integrationKey' ||
      uri.searchParams.get('appSecret') !== 'integrationSecret' ||
      uri.searchParams.get('taxNumber') !== '91320211MA1WML8X6T'
    ) {
      response.writeHead(400).end();
      return;
    }
    attempts++;
    if (attempts === 1) {
      response.writeHead(503).end();
      return;
    }
    response
      .writeHead(200, { 'Content-Type': 'application/json' })
      .end(
        JSON.stringify({
          code: 1,
          content: {
            shopId: parseExactIntegerJSON('9223372036854775807'),
            name: 'Example Company',
            apiState: 1,
            endTime: '2027-01-01 00:00:00',
          },
        }),
      );
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Easyapi fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-easyapi-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = {
    appKey: new SecretString('integrationKey'),
    appSecret: new SecretString('integrationSecret'),
  };
  const provider = new EasyapiClient(
    { baseUrl: 'https://api.easyapi.com' },
    { resolve: async () => credentials },
    {
      send: async (request) => {
        const reply = await fetch(
          `http://127.0.0.1:${address.port}${new URL(request.url).pathname}${new URL(request.url).search}`,
          {
            method: request.method,
            headers: request.headers,
            body: request.body ? Buffer.from(request.body) : undefined,
          },
        );
        return {
          status: reply.status,
          headers: Object.fromEntries(reply.headers),
          body: new Uint8Array(await reply.arrayBuffer()),
        };
      },
    },
  );
  const connection = newConnection(provider, { provider: 'easyapi', name: ConnectionName });
  const flow = new EasyapiInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `easyapi-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { taxNumber: '91320211MA1WML8X6T' });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput(exactIntegerJSONCodec<ShopResult>())).toEqual({
      shopId: parseExactIntegerJSON('9223372036854775807'),
      name: 'Example Company',
      apiState: 1,
      endTime: '2027-01-01 00:00:00',
    });
    expect(attempts).toBe(2);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}, 120_000);
