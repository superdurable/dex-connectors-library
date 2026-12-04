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
import { ContactsClient } from '../../src/client.js';
import { newConnection, type ContactsPage, type DeletedContact } from '../../src/index.js';
import { ConnectionName, ContactsFlow } from '../../examples/contacts/flow.js';
import { ContactMaintenanceFlow } from '../../examples/contacts/maintenance.js';

it('retries a provider 503 and persists contacts through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const maintenanceRequests: Array<[string | undefined, string]> = [];
  const updatePayloads: unknown[] = [];
  let hasUpdated = false;
  const server = createServer(async (request, response) => {
    if (request.headers.authorization !== 'Bearer synthetic-google-contacts-token') { response.writeHead(401).end(); return; }
    const requestURL = new URL(request.url ?? '', 'http://127.0.0.1');
    if (requestURL.pathname.startsWith('/v1/people/c123')) {
      maintenanceRequests.push([request.method, requestURL.pathname]);
      if (request.method === 'GET') {
        const names = hasUpdated ? [{ givenName: 'Dex Example', familyName: 'Updated' }] : [{ givenName: 'Before' }];
        response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({
          resourceName: 'people/c123', names, metadata: { sources: [{ type: 'CONTACT', etag: 'source-etag' }] },
        }));
        return;
      }
      if (request.method === 'PATCH') {
        const chunks: Buffer[] = [];
        for await (const chunk of request) chunks.push(Buffer.from(chunk));
        updatePayloads.push(JSON.parse(Buffer.concat(chunks).toString()));
        hasUpdated = true;
        response.writeHead(412, { 'Content-Type': 'application/json' }).end('{}');
        return;
      }
      response.writeHead(404, { 'Content-Type': 'application/json' }).end(JSON.stringify({
        error: { code: 404, message: 'Contact not found', status: 'NOT_FOUND' },
      }));
      return;
    }
    if (requestURL.pathname !== '/v1/people/me/connections' || requestURL.searchParams.get('pageSize') !== '100' || requestURL.searchParams.get('personFields') !== 'names,emailAddresses') { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({ connections: [{ resourceName: 'people/c123', names: [{ displayName: 'Example Contact' }] }] }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Contacts fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-google-contacts-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new ContactsClient({ baseUrl: `http://127.0.0.1:${address.port}` }, {
    resolve: async () => ({ oauthClientId: 'synthetic-client', oauthClientSecret: new SecretString('synthetic-secret'), accessToken: new SecretString('synthetic-google-contacts-token'), refreshToken: new SecretString('synthetic-refresh') }),
  });
  const connection = newConnection(provider, { provider: 'google-contacts', name: ConnectionName });
  const flow = new ContactsFlow(connection);
  const maintenance = new ContactMaintenanceFlow(connection);
  const registry = new Registry([flow, maintenance]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `google-contacts-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { pageSize: 0, pageToken: '' });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<ContactsPage>().contacts?.[0]?.resourceName).toBe('people/c123');
    expect(attempts).toBe(2);

    const maintenanceId = `google-contact-maintenance-ts-${randomUUID()}`;
    await client.startFlow(maintenance, maintenanceId, { resourceName: 'people/c123' });
    const completed = await client.waitForFlow(maintenanceId, 60_000);
    expect(completed.status, completed.errorMessage).toBe('completed');
    expect(completed.singleOutput<DeletedContact>()).toEqual({ resourceName: 'people/c123' });
    expect(maintenanceRequests).toEqual([
      ['GET', '/v1/people/c123'], ['PATCH', '/v1/people/c123:updateContact'],
      ['GET', '/v1/people/c123'], ['DELETE', '/v1/people/c123:deleteContact'],
    ]);
    expect(updatePayloads).toEqual([{
      resourceName: 'people/c123', metadata: { sources: [{ type: 'CONTACT', etag: 'source-etag' }] },
      names: [{ givenName: 'Dex Example', familyName: 'Updated' }], emailAddresses: [],
    }]);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
