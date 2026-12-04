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
import { CloseClient, newConnection } from '@superdurable/connector-close';
import { ContactInspectionFlow } from '../../examples/close-lookup/flow/contact-inspection.js';
import { TaskInspectionFlow } from '../../examples/close-lookup/flow/task-inspection.js';
import { NoteInspectionFlow } from '../../examples/close-lookup/flow/note-inspection.js';
import { EmailInspectionFlow } from '../../examples/close-lookup/flow/email-inspection.js';
import { SMSInspectionFlow } from '../../examples/close-lookup/flow/sms-inspection.js';
import { MeetingInspectionFlow } from '../../examples/close-lookup/flow/meeting-inspection.js';

const inspections = [
  { Flow: ContactInspectionFlow, collection: '/api/v1/contact/', id: 'cont_example' },
  { Flow: TaskInspectionFlow, collection: '/api/v1/task/', id: 'task_example' },
  { Flow: NoteInspectionFlow, collection: '/api/v1/activity/note/', id: 'acti_example' },
  { Flow: EmailInspectionFlow, collection: '/api/v1/activity/email/', id: 'acti_example' },
  { Flow: SMSInspectionFlow, collection: '/api/v1/activity/sms/', id: 'acti_example' },
  { Flow: MeetingInspectionFlow, collection: '/api/v1/activity/meeting/', id: 'acti_example' },
] as const;

it.each(inspections)(
  'retries and inspects a lead record at $collection',
  async ({ Flow, collection, id }) => {
    const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
    if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running Dex service');
    const limit = collection === '/api/v1/task/' ? 1000 : 0;
    const paths: string[] = [];
    const row = { id, lead_id: 'lead_example' };
    const server = createServer((request, response) => {
      const url = new URL(request.url ?? '/', 'http://localhost');
      paths.push(url.pathname);
      if (request.headers.authorization !== 'Basic ZXhhbXBsZS1rZXk6') {
        response.writeHead(401).end();
        return;
      }
      if (paths.length === 1) {
        response.writeHead(503).end();
        return;
      }
      if (
        url.pathname === collection &&
        url.searchParams.get('lead_id') === 'lead_example' &&
        url.searchParams.get('_limit') === String(limit || 100) &&
        (collection !== '/api/v1/task/' || url.searchParams.get('_type') === 'lead')
      ) {
        const data = url.searchParams.get('_skip') === '10' ? [] : [row];
        response.writeHead(200).end(JSON.stringify({ data, has_more: false }));
        return;
      }
      if (url.pathname === collection + id + '/') {
        response.writeHead(200).end(JSON.stringify(row));
        return;
      }
      response.writeHead(404).end();
    });
    server.listen(0, '127.0.0.1');
    await once(server, 'listening');
    const endpoint = server.address();
    if (!endpoint || typeof endpoint === 'string') throw new Error('provider fixture address missing');
    const directory = await mkdtemp(join(tmpdir(), 'close-records-'));
    const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
    const provider = new CloseClient(
      { baseUrl: `http://127.0.0.1:${endpoint.port}/api/v1` },
      {
        resolve: async () => ({ apiKey: new SecretString('example-key') }),
      },
    );
    const flow = new Flow(newConnection(provider, { provider: 'close', name: 'close' }));
    const registry = new Registry([flow]);
    const worker = new Worker(registry, cache, { serverAddress: address });
    const client = new Client(registry, cache, { serverAddress: address });
    try {
      await worker.start();
      await worker.waitPullRegistered({ timeoutMs: 30_000 });
      for (const skip of [0, 10]) {
        const flowId = `close-record-${randomUUID()}`;
        await client.startFlow(flow, flowId, { leadId: 'lead_example', skip, limit });
        const result = await client.waitForFlow(flowId, 60_000);
        expect(result.status, result.errorMessage).toBe('completed');
        const outcome = result.singleOutput<{ record: { id: string; leadId: string } | null }>();
        if (skip === 0) expect(outcome.record).toMatchObject({ id, leadId: 'lead_example' });
        else expect(outcome.record).toBeNull();
      }
      expect(paths).toEqual([collection, collection, collection + id + '/', collection]);
    } finally {
      await client.close();
      await worker.close();
      cache.close();
      await rm(directory, { recursive: true, force: true });
      await new Promise<void>((resolve) => server.close(() => resolve()));
    }
  },
  90_000,
);
