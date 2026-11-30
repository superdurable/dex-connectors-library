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
import { ResourceUpdateFlow } from '../../examples/close-lookup/flow/resource-update.js';

const cases = [
  {
    resource: 'lead',
    id: 'lead_sample',
    collection: 'lead',
    wireField: 'name',
    document: { id: 'lead_sample', name: 'replacement' },
    expected: { id: 'lead_sample', name: 'replacement' },
  },
  {
    resource: 'contact',
    id: 'cont_sample',
    collection: 'contact',
    wireField: 'name',
    document: { id: 'cont_sample', lead_id: 'lead_sample', name: 'replacement' },
    expected: { id: 'cont_sample', leadId: 'lead_sample', name: 'replacement' },
  },
  {
    resource: 'task',
    id: 'task_sample',
    collection: 'task',
    wireField: 'text',
    document: { id: 'task_sample', lead_id: 'lead_sample', text: 'replacement' },
    expected: { id: 'task_sample', leadId: 'lead_sample', text: 'replacement', isComplete: false },
  },
  {
    resource: 'note',
    id: 'acti_sample',
    collection: 'activity/note',
    wireField: 'note',
    document: { id: 'acti_sample', lead_id: 'lead_sample', note: 'replacement' },
    expected: { id: 'acti_sample', leadId: 'lead_sample', note: 'replacement', title: '', pinned: false },
  },
  {
    resource: 'email',
    id: 'acti_sample',
    collection: 'activity/email',
    wireField: 'subject',
    document: { id: 'acti_sample', lead_id: 'lead_sample', subject: 'replacement' },
    expected: {
      id: 'acti_sample',
      leadId: 'lead_sample',
      subject: 'replacement',
      bodyText: '',
      to: [],
      status: '',
      sender: '',
    },
  },
  {
    resource: 'sms',
    id: 'acti_sample',
    collection: 'activity/sms',
    wireField: 'text',
    document: { id: 'acti_sample', lead_id: 'lead_sample', text: 'replacement' },
    expected: {
      id: 'acti_sample',
      leadId: 'lead_sample',
      text: 'replacement',
      remotePhone: '',
      localPhone: '',
      status: '',
    },
  },
  {
    resource: 'meeting',
    id: 'acti_sample',
    collection: 'activity/meeting',
    wireField: 'user_note_html',
    document: { id: 'acti_sample', lead_id: 'lead_sample', user_note_html: 'replacement' },
    expected: {
      id: 'acti_sample',
      leadId: 'lead_sample',
      userNoteHTML: 'replacement',
      title: '',
      status: '',
      startsAt: '',
      endsAt: '',
    },
  },
] as const;

it('confirms every replacement after an unknown write and a subsequent refusal', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running Dex service');
  const attempts = new Map<string, number>();
  const server = createServer(async (request, response) => {
    const fixture = cases.find(
      (entry) => request.url === '/api/v1/' + entry.collection + '/' + entry.id + '/',
    );
    if (
      !fixture ||
      request.method !== 'PUT' ||
      request.headers.authorization !== 'Basic ZXhhbXBsZS1rZXk6' ||
      request.headers['content-type'] !== 'application/json' ||
      request.headers['idempotency-key'] !== undefined
    ) {
      response.writeHead(403).end('{"error":"unexpected request"}');
      return;
    }
    const chunks: Buffer[] = [];
    for await (const chunk of request) chunks.push(Buffer.from(chunk));
    if (Buffer.concat(chunks).toString() !== JSON.stringify({ [fixture.wireField]: 'replacement' })) {
      response.writeHead(400).end('{"error":"unexpected fields"}');
      return;
    }
    const count = (attempts.get(fixture.resource) ?? 0) + 1;
    attempts.set(fixture.resource, count);
    if (count === 1) response.writeHead(503).end();
    else if (count === 2) response.writeHead(404).end('{"error":"not found"}');
    else response.writeHead(200).end(JSON.stringify(fixture.document));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const endpoint = server.address();
  if (!endpoint || typeof endpoint === 'string') throw new Error('missing local fixture port');
  const directory = await mkdtemp(join(tmpdir(), 'close-update-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new CloseClient(
    { baseUrl: `http://127.0.0.1:${endpoint.port}/api/v1` },
    {
      resolve: async () => ({ apiKey: new SecretString('example-key') }),
    },
  );
  const flow = new ResourceUpdateFlow(newConnection(provider, { provider: 'close', name: 'close' }));
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await Promise.all(
      cases.map(async (entry) => {
        const id = 'close-update-' + randomUUID();
        await client.startFlow(flow, id, {
          resource: entry.resource,
          resourceId: entry.id,
          replacement: 'replacement',
        });
        const result = await client.waitForFlow(id, 60000);
        expect(result.status, result.errorMessage).toBe('completed');
        expect(result.singleOutput()).toEqual(entry.expected);
        expect(attempts.get(entry.resource)).toBe(3);
      }),
    );
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}, 90_000);
