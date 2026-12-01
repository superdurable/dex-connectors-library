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
import { GetResponseClient } from '../../src/client.js';
import { newConnection, type ContactsPage, type CreateContactOutput, type DeleteContactOutput } from '../../src/index.js';
import { ContactMaintenanceFlow, QueueContactFlow } from '../../examples/contact-inspection/contact-writes.js';
import { ConnectionName, ContactInspectionFlow } from '../../examples/contact-inspection/flow.js';

it('retries a provider 503 and persists the contact page through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const creationRequests: unknown[] = [];
  const maintenanceRequests: Array<string | undefined> = [];
  const updatePayloads: unknown[] = [];
  const server = createServer(async (request, response) => {
    if (request.headers['x-auth-token'] !== 'api-key synthetic-api-key') { response.writeHead(401).end(); return; }
    if (request.method === 'POST' && request.url === '/v3/contacts') {
      const chunks: Buffer[] = [];
      for await (const chunk of request) chunks.push(Buffer.from(chunk));
      creationRequests.push(JSON.parse(Buffer.concat(chunks).toString()));
      response.writeHead(creationRequests.length === 1 ? 503 : 202).end();
      return;
    }
    if (request.url === '/v3/contacts/abc123') {
      maintenanceRequests.push(request.method);
      if (request.method === 'DELETE') { response.writeHead(204).end(); return; }
      const chunks: Buffer[] = [];
      for await (const chunk of request) chunks.push(Buffer.from(chunk));
      updatePayloads.push(JSON.parse(Buffer.concat(chunks).toString()));
      const contactId = maintenanceRequests.length === 1 ? 'wrong456' : 'abc123';
      response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({
        contactId, email: 'ada@example.com', name: 'Dex example',
      }));
      return;
    }
    if (request.url !== '/v3/contacts?page=1&perPage=20') { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify([{ contactId: 'abc123', email: 'ada@example.com', name: 'Ada Lovelace' }]));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('GetResponse fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-getresponse-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new GetResponseClient({ baseUrl: `http://127.0.0.1:${address.port}/v3` }, {
    resolve: async () => ({ apiKey: new SecretString('synthetic-api-key') }),
  });
  const connection = newConnection(provider, { provider: 'getresponse', name: ConnectionName });
  const flow = new ContactInspectionFlow(connection);
  const queue = new QueueContactFlow(connection);
  const maintenance = new ContactMaintenanceFlow(connection);
  const registry = new Registry([flow, queue, maintenance]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `getresponse-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { page: 1, perPage: 20 });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<ContactsPage>().contacts?.[0]?.contactId).toBe('abc123');
    expect(attempts).toBe(2);

    const createId = `getresponse-ts-queue-${randomUUID()}`;
    await client.startFlow(queue, createId, { email: 'ada@example.com', campaignId: 'list123', name: 'Ada' });
    const accepted = await client.waitForFlow(createId, 60_000);
    expect(accepted.status, accepted.errorMessage).toBe('completed');
    expect(accepted.singleOutput<CreateContactOutput>()).toEqual({ email: 'ada@example.com', campaignId: 'list123' });
    const expectedCreate = { email: 'ada@example.com', campaign: { campaignId: 'list123' }, name: 'Ada' };
    expect(creationRequests).toEqual([expectedCreate, expectedCreate]);

    const maintenanceId = `getresponse-ts-maintenance-${randomUUID()}`;
    await client.startFlow(maintenance, maintenanceId, { contactId: 'abc123', name: 'Dex example' });
    const deleted = await client.waitForFlow(maintenanceId, 60_000);
    expect(deleted.status, deleted.errorMessage).toBe('completed');
    expect(deleted.singleOutput<DeleteContactOutput>()).toEqual({ contactId: 'abc123' });
    expect(maintenanceRequests).toEqual(['POST', 'POST', 'DELETE']);
    expect(updatePayloads).toEqual([{ name: 'Dex example' }, { name: 'Dex example' }]);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
