// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString, StaticCredentialProvider } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { PandaDocClient, newConnection, type DocumentAction, type DocumentPage, type DocumentStatus } from '../../src/index.js';
import {
  CreateDocumentFlow, DeleteDocumentFlow, ListDocumentsFlow, SendDocumentFlow, UpdateDocumentFlow,
} from '../../examples/document-inspection/documents.js';
import { ConnectionName } from '../../examples/document-inspection/flow.js';

it('recovers document creation before resending and verifies each document Flow through Dex', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const documentId = 'synthetic-document';
  const templateId = 'synthetic-template';
  const recipients = [{ email: 'signer@example.invalid', role: 'Signer' }];
  const calls: string[] = [];
  let name = 'Draft';
  let marker = '';
  const reference = { provider: 'pandadoc', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { apiKey: new SecretString('sample-pandadoc-api-key') }]]);
  const provider = new PandaDocClient({ baseUrl: 'http://127.0.0.1:12345/public/v1' }, credentials, {
    send: async request => {
      const url = new URL(request.url);
      const path = url.pathname;
      const method = request.method;
      const reply = (status: number, value?: object) => ({ status, headers: {}, body: Buffer.from(value ? JSON.stringify(value) : '') });
      const payload = request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined;
      expect(request.headers?.Authorization).toBe('API-Key sample-pandadoc-api-key');
      if (path === '/public/v1/documents' && method === 'POST') {
        expect(marker).toBe('');
        expect(payload).toMatchObject({ name, template_uuid: templateId, recipients });
        marker = payload.metadata.dex_call_id;
        expect(marker).toBeTruthy();
        calls.push('create');
        return reply(500);
      }
      if (path === '/public/v1/documents') {
        expect(method).toBe('GET');
        if (url.searchParams.has('metadata_dex_call_id')) {
          expect(url.searchParams.get('metadata_dex_call_id')).toBe(marker);
          expect(url.searchParams.get('count')).toBe('2');
          calls.push('confirm');
        } else {
          expect(url.searchParams.get('q')).toBe('Draft');
          expect(url.searchParams.get('count')).toBe('10');
          calls.push('list');
        }
        return reply(200, { count: 1, results: [{ id: documentId, name, status: 'document.draft' }] });
      }
      if (path === `/public/v1/documents/${documentId}/send`) {
        expect(method).toBe('POST');
        expect(payload).toEqual({ subject: 'Review', message: '', silent: true });
        calls.push('send');
        return reply(calls.filter(call => call === 'send').length === 1 ? 500 : 204);
      }
      expect(path).toBe(`/public/v1/documents/${documentId}`);
      if (method === 'PATCH') {
        expect(payload).toEqual({ name: 'Renamed' });
        name = 'Renamed';
        calls.push('update');
        return reply(204);
      }
      expect(method).toBe('DELETE');
      calls.push('delete');
      return reply(404, { error: { message: 'Document not found' } });
    },
  });
  const connection = newConnection(provider, reference);
  const create = new CreateDocumentFlow(connection);
  const search = new ListDocumentsFlow(connection);
  const update = new UpdateDocumentFlow(connection);
  const send = new SendDocumentFlow(connection);
  const remove = new DeleteDocumentFlow(connection);
  const registry = new Registry([create, search, update, send, remove]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-pandadoc-documents-'));
  const cache = openBlobCache({ directory, maxBytes: 1 << 24 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const created = (await run(create, { templateId, name: 'Draft', recipients })).singleOutput<DocumentStatus>();
    const listed = (await run(search, { query: 'Draft', count: 10, page: 1 })).singleOutput<DocumentPage>();
    const updated = (await run(update, { documentId: created.id, name: 'Renamed' })).singleOutput<DocumentAction>();
    const sent = (await run(send, { documentId: created.id, subject: 'Review', silent: true })).singleOutput<DocumentAction>();
    const deleted = (await run(remove, { documentId: created.id })).singleOutput<DocumentAction>();
    expect(created.id).toBe(documentId);
    expect(listed.results).toEqual([created]);
    expect([updated.documentId, sent.documentId, deleted.documentId]).toEqual([documentId, documentId, documentId]);
    expect(calls).toEqual(['create', 'confirm', 'list', 'update', 'send', 'send', 'delete']);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function run<Input>(flow: Flow<Input>, value: Input) {
    const flowId = `pandadoc-typescript-documents-${randomUUID()}`;
    await client.startFlow(flow, flowId, value);
    const result = await client.waitForFlow(flowId, 45_000);
    expect(result.status, result.errorMessage).toBe('completed');
    return result;
  }
}, 120_000);
