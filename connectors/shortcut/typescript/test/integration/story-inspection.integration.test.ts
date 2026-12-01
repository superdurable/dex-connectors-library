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
import { ShortcutClient } from '../../src/client.js';
import { newConnection, type DeleteStoryOutput, type SearchStoriesOutput, type StoryMetadata, type Credentials } from '../../src/index.js';
import { ConnectionName, StoryInspectionFlow } from '../../examples/story-inspection/flow.js';
import { StoryLifecycleFlow, StorySearchFlow } from '../../examples/story-inspection/lifecycle.js';

it('runs story reads and mutations through real Dex and retries transient failures', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const storyId = '12345';
  const requests: string[] = [];
  const bodies: unknown[] = [];
  const attempts: Record<string, number> = {};
  const story = { id: 12345, name: 'Example story', story_type: 'chore', workflow_state_id: 678, archived: false };
  const server = createServer(async (request, response) => {
    const method = request.method ?? '';
    const path = request.url ?? '';
    if (request.headers['shortcut-token'] !== 'sample-shortcut-token') { response.writeHead(401).end(); return; }
    requests.push(method);
    const attempt = attempts[method] = (attempts[method] ?? 0) + 1;
    const answer = (status: number, body: unknown) => response.writeHead(status, { 'Content-Type': 'application/json' }).end(JSON.stringify(body));
    if (method === 'GET' && path.startsWith('/api/v3/search/stories?')) {
      answer(200, { data: [story], total: 1 }); return;
    }
    if (method === 'GET' && path === '/api/v3/stories/12345') {
      answer(attempt === 1 ? 503 : 200, story); return;
    }
    if (method === 'POST' || method === 'PUT') {
      const chunks: Buffer[] = [];
      for await (const chunk of request) chunks.push(Buffer.from(chunk));
      bodies.push(JSON.parse(Buffer.concat(chunks).toString()) as unknown);
      if (method === 'POST') { answer(attempt === 1 ? 503 : 201, story); return; }
      answer(200, { ...story, name: 'Renamed story' }); return;
    }
    if (method === 'DELETE' && path === '/api/v3/stories/12345') {
      answer(attempt === 1 ? 500 : 404, { message: 'not found' }); return;
    }
    answer(400, { message: 'unexpected fixture request' });
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Shortcut fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-shortcut-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { apiToken: new SecretString('sample-shortcut-token') };
  const provider = new ShortcutClient({ baseUrl: `http://127.0.0.1:${address.port}/api/v3` }, {
    resolve: async () => credentials,
  });
  const connection = newConnection(provider, { provider: 'shortcut', name: ConnectionName });
  const flow = new StoryInspectionFlow(connection);
  const search = new StorySearchFlow(connection);
  const lifecycle = new StoryLifecycleFlow(connection);
  const registry = new Registry([flow, search, lifecycle]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `shortcut-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { storyId });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<StoryMetadata>().storyId).toBe(storyId);
    const searchId = `shortcut-search-typescript-${randomUUID()}`;
    await client.startFlow(search, searchId, { query: 'is:story' });
    const searchResult = await client.waitForFlow(searchId, 30_000);
    expect(searchResult.status, searchResult.errorMessage).toBe('completed');
    expect(searchResult.singleOutput<SearchStoriesOutput>().stories?.map(item => item.storyId)).toEqual([storyId]);

    const lifecycleId = `shortcut-lifecycle-typescript-${randomUUID()}`;
    await client.startFlow(lifecycle, lifecycleId, { workflowStateId: '678', title: 'Example story', updatedTitle: 'Renamed story' });
    const lifecycleResult = await client.waitForFlow(lifecycleId, 30_000);
    expect(lifecycleResult.status, lifecycleResult.errorMessage).toBe('completed');
    expect(lifecycleResult.singleOutput<DeleteStoryOutput>().storyId).toBe(storyId);
    expect(requests).toEqual(['GET', 'GET', 'GET', 'POST', 'POST', 'PUT', 'DELETE', 'DELETE']);
    expect(bodies).toEqual([
      { name: 'Example story', story_type: 'chore', workflow_state_id: 678 },
      { name: 'Example story', story_type: 'chore', workflow_state_id: 678 },
      { name: 'Renamed story' },
    ]);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
