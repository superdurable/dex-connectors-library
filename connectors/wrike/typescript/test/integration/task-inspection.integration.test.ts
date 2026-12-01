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
import { WrikeClient } from '../../src/client.js';
import { newConnection, type TaskStatus, type Credentials, type TaskPage } from '../../src/index.js';
import { ConnectionName, TaskInspectionFlow } from '../../examples/task-inspection/flow.js';
import { TaskLifecycleFlow, TaskListingFlow } from '../../examples/task-inspection/lifecycle.js';

it('retries a provider 503 and persists the task through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const taskId = 'IEAAAABC';
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Bearer sample-wrike-api-token') { response.writeHead(401).end(); return; }
    if (request.url !== `/api/tasks/${encodeURIComponent(taskId)}`) { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({
      kind: 'tasks', data: [{ id: taskId, status: 'Active', title: 'Example task' }],
    }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Wrike fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-wrike-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { apiToken: new SecretString('sample-wrike-api-token') };
  const provider = new WrikeClient({ baseUrl: `http://127.0.0.1:${address.port}/api` }, {
    resolve: async () => credentials,
  });
  const connection = newConnection(provider, { provider: 'wrike', name: ConnectionName });
  const flow = new TaskInspectionFlow(connection);
  const managementRequests: string[] = [];
  const task = { id: taskId, title: 'Example task', status: 'Active', description: 'fixture only' };
  const management = new WrikeClient({}, { resolve: async () => credentials }, {
    async send(request) {
      expect(request.headers?.Authorization).toBe('Bearer sample-wrike-api-token');
      const url = new URL(request.url);
      managementRequests.push(request.method);
      const reply = (status: number, data: unknown) => ({ status, headers: {}, body: Buffer.from(JSON.stringify(data)) });
      if (request.method === 'GET') {
        expect(url.pathname + url.search).toBe('/api/v4/folders/IEAFOLDER/tasks?pageSize=2');
        return reply(200, { kind: 'tasks', data: [task], nextPageToken: 'next==' });
      }
      if (request.method === 'POST') {
        expect(url.pathname).toBe('/api/v4/folders/IEAFOLDER/tasks');
        expect(url.searchParams.get('title')).toBe('Example task');
        return managementRequests.length === 2 ? reply(503, {}) : reply(200, { kind: 'tasks', data: [task] });
      }
      expect(url.pathname).toBe('/api/v4/tasks/IEAAAABC');
      if (request.method === 'PUT') expect(url.searchParams.get('title')).toBe('Renamed');
      else expect(request.method).toBe('DELETE');
      return reply(200, { kind: 'tasks', data: [{ ...task, title: 'Renamed' }] });
    },
  });
  const managementConnection = newConnection(management, { provider: 'wrike', name: ConnectionName });
  const listing = new TaskListingFlow(managementConnection);
  const lifecycle = new TaskLifecycleFlow(managementConnection);
  const registry = new Registry([flow, listing, lifecycle]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `wrike-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { taskId });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<TaskStatus>().id).toBe(taskId);
    expect(result.singleOutput<TaskStatus>().status).toBe('Active');
    expect(attempts).toBe(2);

    const listingId = `wrike-typescript-listing-${randomUUID()}`;
    await client.startFlow(listing, listingId, { folderId: 'IEAFOLDER', pageSize: 2 });
    const listed = await client.waitForFlow(listingId, 60_000);
    expect(listed.status, listed.errorMessage).toBe('completed');
    expect(listed.singleOutput<TaskPage>()).toEqual({
      data: [{ id: taskId, title: 'Example task', status: 'Active' }], nextPageToken: 'next==',
    });

    const lifecycleId = `wrike-typescript-lifecycle-${randomUUID()}`;
    await client.startFlow(lifecycle, lifecycleId, { folderId: 'IEAFOLDER', title: 'Example task', updatedTitle: 'Renamed' });
    const completed = await client.waitForFlow(lifecycleId, 60_000);
    expect(completed.status, completed.errorMessage).toBe('completed');
    expect(completed.singleOutput<TaskStatus>()).toEqual({ id: taskId, title: 'Renamed', status: 'Active' });
    expect(managementRequests).toEqual(['GET', 'POST', 'POST', 'PUT', 'DELETE']);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
