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
import { CreateRecordFlow } from '../../examples/close-lookup/flow/create-record.js';
import { SendDraftFlow } from '../../examples/close-lookup/flow/send-draft.js';
import { ProviderTransportError, sendProviderRequest } from '@superdurable/connectors-sdk/providerhttp';

const leadId = 'lead_integration';
const text = 'Checked by the Worker';
const recipient = 'reader@example.test';
const localPhone = '+14155550170';
const remotePhone = '+14155550171';
const creations = [
  { resource: 'lead', path: 'lead', request: { name: text }, record: { id: leadId, name: text } },
  {
    resource: 'contact',
    path: 'contact',
    request: { lead_id: leadId, name: text },
    record: { id: 'cont_test', lead_id: leadId, name: text },
  },
  {
    resource: 'task',
    path: 'task',
    request: { _type: 'lead', lead_id: leadId, text },
    record: { id: 'task_test', lead_id: leadId, text },
  },
  {
    resource: 'note',
    path: 'activity/note',
    request: { lead_id: leadId, note: text },
    record: { id: 'acti_note', lead_id: leadId, note: text },
  },
  {
    resource: 'email',
    path: 'activity/email',
    request: { lead_id: leadId, status: 'draft', to: [recipient], subject: text, body_text: text },
    record: {
      id: 'acti_email',
      lead_id: leadId,
      status: 'draft',
      to: [recipient],
      subject: text,
      body_text: text,
    },
  },
  {
    resource: 'sms',
    path: 'activity/sms',
    request: { lead_id: leadId, status: 'draft', local_phone: localPhone, remote_phone: remotePhone, text },
    record: {
      id: 'acti_sms',
      lead_id: leadId,
      status: 'draft',
      local_phone: localPhone,
      remote_phone: remotePhone,
      text,
    },
  },
] as const;

it('retries bounded creates and reads existing drafts before another send', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running Dex service');
  const attempts = new Map<string, number>();
  const draftRequests = new Map<string, string[]>();
  const server = createServer(async (request, response) => {
    if (
      request.headers.authorization !== 'Basic ZXhhbXBsZS1rZXk6' ||
      request.headers['idempotency-key'] !== undefined
    ) {
      response.writeHead(403).end('{"error":"unexpected credentials"}');
      return;
    }
    const chunks: Buffer[] = [];
    for await (const chunk of request) chunks.push(Buffer.from(chunk));
    const content = Buffer.concat(chunks).toString();
    const creation = creations.find((item) => request.url === '/api/v1/' + item.path + '/');
    if (creation && request.method === 'POST') {
      expect(request.headers['content-type']).toBe('application/json');
      expect(JSON.parse(content)).toEqual(creation.request);
      const count = (attempts.get(creation.resource) ?? 0) + 1;
      attempts.set(creation.resource, count);
      if (count <= (creation.resource === 'lead' ? 2 : 1)) {
        response.writeHead(500).end();
        return;
      }
      response.writeHead(201).end(JSON.stringify(creation.record));
      return;
    }
    const channel = ['email', 'sms'].find(
      (kind) => request.url === '/api/v1/activity/' + kind + '/acti_' + kind + '/',
    );
    if (!channel) {
      response.writeHead(404).end('{"error":"unknown resource"}');
      return;
    }
    const history = draftRequests.get(channel) ?? [];
    history.push(request.method ?? '');
    draftRequests.set(channel, history);
    if (request.method === 'PUT') {
      expect(JSON.parse(content)).toEqual({ status: 'outbox' });
      if (history.length === 1) {
        response.writeHead(500).end();
        return;
      }
    } else {
      expect(request.method).toBe('GET');
      expect(content).toBe('');
    }
    response.writeHead(200).end(
      JSON.stringify({
        id: 'acti_' + channel,
        lead_id: leadId,
        status: channel === 'email' ? 'sent' : request.method === 'GET' ? 'draft' : 'outbox',
      }),
    );
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const endpoint = server.address();
  if (!endpoint || typeof endpoint === 'string') throw new Error('missing local fixture port');
  const directory = await mkdtemp(join(tmpdir(), 'close-create-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  let leadAttempts = 0;
  const provider = new CloseClient(
    { baseUrl: `http://127.0.0.1:${endpoint.port}/api/v1` },
    {
      resolve: async () => ({ apiKey: new SecretString('example-key') }),
    },
    {
      send: async (request) => {
        if (request.method === 'POST' && request.url.endsWith('/lead/') && ++leadAttempts === 3)
          throw new ProviderTransportError(true);
        return sendProviderRequest(request);
      },
    },
  );
  const connection = newConnection(provider, { provider: 'close', name: 'close' });
  const create = new CreateRecordFlow(connection),
    draft = new SendDraftFlow(connection);
  const registry = new Registry([create, draft]);
  const worker = new Worker(registry, cache, { serverAddress: address }),
    client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30000 });
    await Promise.all(
      creations.map(async (fixture) => {
        const id = 'close-create-' + randomUUID();
        await client.startFlow(create, id, {
          resource: fixture.resource,
          ...(fixture.resource === 'lead' ? {} : { leadId }),
          text,
          recipient: fixture.resource === 'sms' ? remotePhone : recipient,
          sender: localPhone,
        });
        const result = await client.waitForFlow(id, 60000);
        expect(result.status, result.errorMessage).toBe('completed');
        expect(result.singleOutput()).toMatchObject({ id: fixture.record.id });
        expect(attempts.get(fixture.resource)).toBe(fixture.resource === 'lead' ? 3 : 2);
      }),
    );
    expect(leadAttempts).toBe(4);
    for (const channel of ['email', 'sms']) {
      const id = 'close-draft-' + randomUUID();
      await client.startFlow(draft, id, { channel, draftId: 'acti_' + channel });
      const result = await client.waitForFlow(id, 60000);
      expect(result.status, result.errorMessage).toBe('completed');
      expect(result.singleOutput()).toMatchObject({
        id: 'acti_' + channel,
        status: channel === 'email' ? 'sent' : 'outbox',
      });
      expect(draftRequests.get(channel)).toEqual(
        channel === 'email' ? ['PUT', 'GET'] : ['PUT', 'GET', 'PUT'],
      );
    }
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}, 90_000);
