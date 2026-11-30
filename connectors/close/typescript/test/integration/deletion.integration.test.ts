// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { CloseClient, newConnection } from '@superdurable/connector-close';
import { SecretString } from '@superdurable/connectors-sdk';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { expect, it } from 'vitest';
import { ResourceDeletionFlow } from '../../examples/close-lookup/flow/resource-deletion.js';

const selections = [
  ['lead', 'lead_sample', 'lead'],
  ['contact', 'cont_sample', 'contact'],
  ['opportunity', 'oppo_sample', 'opportunity'],
  ['task', 'task_sample', 'task'],
  ['note', 'acti_note', 'activity/note'],
  ['call', 'acti_call', 'activity/call'],
  ['email', 'acti_email', 'activity/email'],
  ['sms', 'acti_sms', 'activity/sms'],
  ['meeting', 'acti_meeting', 'activity/meeting'],
] as const;

it('confirms each deletion after an unknown write and a subsequent 404', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running Dex service');
  const attempts = new Map<string, number>();
  const server = createServer((request, response) => {
    if (
      request.method !== 'DELETE' ||
      request.headers.authorization !== 'Basic ZXhhbXBsZS1rZXk6' ||
      request.headers['idempotency-key'] !== undefined
    ) {
      response.writeHead(403).end('{"error":"unexpected request"}');
      return;
    }
    const path = request.url ?? '';
    const count = (attempts.get(path) ?? 0) + 1;
    attempts.set(path, count);
    if (path.endsWith('/cont_absent/')) {
      response.writeHead(404).end('{"error":"not found"}');
      return;
    }
    if (count === 1) {
      response.writeHead(503).end();
      return;
    }
    if (count === 2) {
      response.writeHead(404).end('{"error":"not found"}');
      return;
    }
    response.writeHead(200).end('{}');
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const endpoint = server.address();
  if (!endpoint || typeof endpoint === 'string') throw new Error('missing local fixture port');
  const directory = await mkdtemp(join(tmpdir(), 'close-delete-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new CloseClient(
    { baseUrl: `http://127.0.0.1:${endpoint.port}/api/v1` },
    {
      resolve: async () => ({ apiKey: new SecretString('example-key') }),
    },
  );
  const flow = new ResourceDeletionFlow(newConnection(provider, { provider: 'close', name: 'close' }));
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await Promise.all(
      selections.map(async ([resource, resourceId, collection]) => {
        const flowId = `close-delete-${randomUUID()}`;
        await client.startFlow(flow, flowId, { resource, resourceId });
        const result = await client.waitForFlow(flowId, 60_000);
        expect(result.status, result.errorMessage).toBe('completed');
        expect(result.singleOutput()).toEqual({ [resource + 'Id']: resourceId });
        expect(attempts.get(`/api/v1/${collection}/${resourceId}/`)).toBe(3);
      }),
    );
    const absentId = `close-absent-${randomUUID()}`;
    await client.startFlow(flow, absentId, { resource: 'contact', resourceId: 'cont_absent' });
    const absent = await client.waitForFlow(absentId, 60_000);
    expect(absent.status, absent.errorMessage).toBe('completed');
    expect(absent.singleOutput()).toEqual({ contactId: 'cont_absent' });
    expect(attempts.get('/api/v1/contact/cont_absent/')).toBe(1);
    expect(attempts.size).toBe(selections.length + 1);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}, 90_000);
