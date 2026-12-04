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
import { InstagramBusinessClient } from '../../src/client.js';
import { newConnection, type MediaListPage } from '../../src/index.js';
import { AccountMediaFlow } from '../../examples/media-list/account-media.js';
import { ConnectionName, MediaListFlow } from '../../examples/media-list/flow.js';

it('retries a provider 503 and persists the media page through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Bearer synthetic-instagram-token') {
      response.writeHead(401).end();
      return;
    }
    if (
      request.url !==
      '/v25.0/17900000000000001/media?fields=id%2Ccaption%2Cmedia_type%2Ctimestamp%2Cpermalink&limit=100&after=cursor'
    ) {
      response.writeHead(404).end();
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
          data: [
            {
              id: '17900000000000001',
              caption: 'Hello',
              media_type: 'IMAGE',
              timestamp: '2026-11-08T10:00:00+0000',
              permalink: 'https://www.instagram.com/p/example/',
            },
          ],
        }),
      );
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Instagram Business fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-instagram-business-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new InstagramBusinessClient(
    { baseUrl: `http://127.0.0.1:${address.port}/v25.0` },
    {
      resolve: async () => ({ userAccessToken: new SecretString('synthetic-instagram-token') }),
    },
  );
  const connection = newConnection(provider, { provider: 'instagram-business', name: ConnectionName });
  const flow = new MediaListFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `instagram-business-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { igUserId: '17900000000000001', after: 'cursor' });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<MediaListPage>().media?.[0]?.id).toBe('17900000000000001');
    expect(attempts).toBe(2);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}, 120_000);

it('retries only the detail Step and completes an empty page through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const paths: string[] = [];
  const media = { id: '222', media_type: 'IMAGE', timestamp: '2026-11-08', caption: 'Listed' };
  const server = createServer((request, response) => {
    const url = new URL(request.url ?? '', 'http://localhost');
    const path = url.pathname;
    paths.push(path);
    expect(request.method).toBe('GET');
    expect(request.headers.authorization).toBe('Bearer synthetic-instagram-token');
    let body: unknown;
    if (path === '/111' || path === '/333') {
      expect(url.searchParams.get('fields')).toBe('id,username,media_count');
      body = { id: path.slice(1), username: 'publisher', media_count: 1, private: 'omitted' };
    } else if (path.endsWith('/media')) {
      expect(url.searchParams.get('limit')).toBe('100');
      body = { data: path === '/111/media' ? [media] : [] };
    } else {
      expect(path).toBe('/222');
      expect(url.searchParams.get('fields')).toBe('id,caption,media_type,timestamp,permalink');
      if (paths.filter((value) => value === '/222').length === 1) {
        response.writeHead(503).end();
        return;
      }
      body = { ...media, caption: 'Detail', private: 'omitted' };
    }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify(body));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Instagram Business fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-instagram-business-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new InstagramBusinessClient(
    { baseUrl: `http://127.0.0.1:${address.port}` },
    {
      resolve: async () => ({ userAccessToken: new SecretString('synthetic-instagram-token') }),
    },
  );
  const connection = newConnection(provider, { provider: 'instagram-business', name: ConnectionName });
  const flow = new AccountMediaFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    for (const igUserId of ['111', '333']) {
      const flowId = `instagram-account-typescript-${randomUUID()}`;
      await client.startFlow(flow, flowId, { igUserId });
      const result = await client.waitForFlow(flowId, 60_000);
      expect(result.status, result.errorMessage).toBe('completed');
      expect(result.singleOutput()).toEqual({
        account: { id: igUserId, username: 'publisher', mediaCount: 1 },
        media:
          igUserId === '111'
            ? { id: '222', mediaType: 'IMAGE', timestamp: '2026-11-08', caption: 'Detail', permalink: '' }
            : null,
      });
    }
    expect(paths).toEqual(['/111', '/111/media', '/222', '/222', '/333', '/333/media']);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}, 120_000);
