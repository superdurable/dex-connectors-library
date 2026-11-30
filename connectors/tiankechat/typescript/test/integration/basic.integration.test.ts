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
import { TiankeChatClient } from '../../src/client.js';
import {
  newConnection,
  exactIntegerJSONCodec,
  type ListKnowledgeEntriesOutput,
  type Credentials,
} from '../../src/index.js';
import { ConnectionName, TiankeChatInspectionFlow } from '../../examples/basic/flow.js';

it('retries a provider 503 and persists the result through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer((_request, response) => {
    attempts++;
    if (attempts === 1) {
      response.writeHead(503).end();
      return;
    }
    response
      .writeHead(200, { 'Content-Type': 'application/json' })
      .end(
        '{"ok":true,"total":1,"page":1,"limit":20,"items":[{"id":9223372036854775807,"category":"物流","active":false,"hit_count":9007199254740993}]}',
      );
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('TiankeChat fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-tiankechat-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = {
    appId: 'ap_REDACTED_APP_ID',
    appSecret: new SecretString('tks_REDACTED_APP_SECRET'),
  };
  const provider = new TiankeChatClient(
    { baseUrl: `http://127.0.0.1:${address.port}` },
    { resolve: async () => credentials },
  );
  const connection = newConnection(provider, { provider: 'tiankechat', name: ConnectionName });
  const flow = new TiankeChatInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `tiankechat-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, {});
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    const output = result.singleOutput(exactIntegerJSONCodec<ListKnowledgeEntriesOutput>());
    expect(JSON.stringify(output)).toBe(
      '{"entries":[{"id":9223372036854775807,"category":"物流","active":false,"hitCount":9007199254740993}],"total":1,"page":1,"limit":20}',
    );
    expect(attempts).toBe(2);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}, 120_000);
