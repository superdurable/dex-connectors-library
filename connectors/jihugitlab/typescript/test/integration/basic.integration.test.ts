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
import { JiHuGitLabClient } from '../../src/client.js';
import { exactIntegerJSONCodec, newConnection, type Credentials } from '../../src/index.js';
import { ConnectionName, JiHuGitLabInspectionFlow } from '../../examples/basic/flow.js';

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
    if (attempts === 3) {
      response
        .writeHead(200)
        .end('[{"id":1,"name":"prefix:integration-token","path_with_namespace":"group/p"}]');
      return;
    }
    response
      .writeHead(200, { 'Content-Type': 'application/json', 'X-Next-Page': '+003' })
      .end(
        '[{"id":9223372036854775807,"name":"Example Project","path_with_namespace":"example-group/example-project"}]',
      );
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string')
    throw new Error('JiHuGitLab fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-jihugitlab-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { apiKey: new SecretString('integration-token') };
  const provider = new JiHuGitLabClient(
    {},
    { resolve: async () => credentials },
    {
      send: async (request) => {
        const reply = await fetch(`http://127.0.0.1:${address.port}`, {
          method: request.method,
          headers: request.headers,
          body: request.body ? Buffer.from(request.body) : undefined,
        });
        return {
          status: reply.status,
          headers: Object.fromEntries(reply.headers),
          body: new Uint8Array(await reply.arrayBuffer()),
        };
      },
    },
  );
  const connection = newConnection(provider, { provider: 'jihugitlab', name: ConnectionName });
  const flow = new JiHuGitLabInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `jihugitlab-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { page: 2, perPage: 10 });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput(exactIntegerJSONCodec())).toEqual({
      projects: [
        {
          id: exactIntegerJSONCodec().decode({ kind: 'json', data: '9223372036854775807' }),
          name: 'Example Project',
          path: 'example-group/example-project',
        },
      ],
      nextPage: 3,
    });
    expect(attempts).toBe(2);
    const rejectedId = flowId + '-echo';
    await client.startFlow(flow, rejectedId, { page: 1, perPage: 2 });
    const rejected = await client.waitForFlow(rejectedId, 60_000);
    expect(rejected.status).toBe('failed');
    expect(rejected.errorMessage).not.toContain('integration-token');
    expect(attempts).toBe(3);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}, 120_000);
