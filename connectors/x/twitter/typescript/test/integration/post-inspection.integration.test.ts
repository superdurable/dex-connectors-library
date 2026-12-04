// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { XClient } from '../../src/client.js';
import { newConnection, newProjectConnection, type PostMetadata, type Credentials } from '../../src/index.js';
import { AuthorPostsFlow } from '../../examples/post-inspection/author-posts.js';
import { ConnectionName, PostInspectionFlow } from '../../examples/post-inspection/flow.js';

it('retries a provider 503 and persists the post through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const postId = '1845123456789012345';
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Bearer sample-x-access-token') {
      response.writeHead(401).end();
      return;
    }
    if (request.url !== `/2/tweets/${encodeURIComponent(postId)}`) {
      response.writeHead(404).end();
      return;
    }
    attempts++;
    if (attempts === 1) {
      response.writeHead(503).end();
      return;
    }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(
      JSON.stringify({
        data: { id: postId, text: 'Example public Post' },
      }),
    );
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('X fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-x-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { accessToken: new SecretString('sample-x-access-token') };
  const provider = new XClient(
    { baseUrl: `http://127.0.0.1:${address.port}/2` },
    {
      resolve: async () => credentials,
    },
  );
  const connection = newConnection(provider, { provider: 'x-twitter', name: ConnectionName });
  const flow = new PostInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `x-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { postId });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<PostMetadata>().id).toBe(postId);
    expect(attempts).toBe(2);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}, 120_000);

it('retries recent search without repeating the successful profile lookup', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const paths: string[] = [];
  const server = createServer((request, response) => {
    const path = request.url ?? '';
    paths.push(path);
    if (request.headers.authorization !== 'Bearer sample-x-access-token') {
      response.writeHead(401).end();
      return;
    }
    if (path === '/2/users/by/username/Ada') {
      response.writeHead(200).end(JSON.stringify({ data: { id: '123', name: 'Ada', username: 'ada' } }));
      return;
    }
    if (path !== '/2/tweets/search/recent?max_results=10&query=from%3Aada') {
      response.writeHead(400).end();
      return;
    }
    if (paths.length === 2) {
      response.writeHead(503).end();
      return;
    }
    response.writeHead(200).end(
      JSON.stringify({
        data: [{ id: '42', text: 'Recent Post' }],
        meta: { result_count: 1, next_token: 'page2=' },
      }),
    );
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('X fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-x-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const path = join(directory, 'connections.json');
  await writeFile(
    path,
    JSON.stringify({
      schemaVersion: 'connectors.dex.dev/local-connections/v1alpha1',
      connections: [
        {
          connectorId: 'x-twitter',
          connectionName: ConnectionName,
          provider: 'x-twitter',
          modulePath: 'github.com/superdurable/dex-connectors-library/connectors/x/twitter/go',
          configuration: { baseUrl: `http://127.0.0.1:${address.port}/2` },
          credentials: { access_token: 'sample-x-access-token' },
        },
      ],
    }),
    { mode: 0o600 },
  );
  const project = await loadFromEnvironment({ DEX_CONNECTOR_CONFIG_FILE: path });
  const connection = newProjectConnection(project, ConnectionName);
  const flow = new AuthorPostsFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `x-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { username: 'Ada' });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual({ data: [{ id: '42', text: 'Recent Post' }], nextToken: 'page2=' });
    expect(paths).toEqual([
      '/2/users/by/username/Ada',
      '/2/tweets/search/recent?max_results=10&query=from%3Aada',
      '/2/tweets/search/recent?max_results=10&query=from%3Aada',
    ]);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}, 120_000);
