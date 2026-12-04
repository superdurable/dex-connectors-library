// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { SecretString, StaticCredentialProvider } from '@superdurable/connectors-sdk';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { GmailClient, GmailConnection, type Label, type LabelsList, type MessagesPage, type Thread, type ThreadsPage } from '@superdurable/connector-google-gmail';
import { expect, it } from 'vitest';
import {
  MailboxLabelListFlow, MailboxLabelReadFlow, MailboxMessageSearchFlow, MailboxThreadReadFlow, MailboxThreadSearchFlow,
} from './mailbox-flows.js';
import { ConnectionName } from './read-flow.js';

it('runs all mailbox queries through a real Dex Worker and simulated Gmail', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running Dex service');
  const requests: string[] = [];
  const label = { id: 'INBOX', name: 'Inbox', type: 'system', messagesUnread: 2 };
  const thread = {
    id: 'thread-1', snippet: 'One message',
    messages: [{ id: 'message-1', threadId: 'thread-1', internalDate: '1000', payload: { mimeType: 'text/plain', body: { data: 'aGVsbG8' } } }],
  };
  const reference = { provider: 'google', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { accessToken: new SecretString('synthetic-token'), primaryEmail: 'owner@example.com' }]]);
  const gmail = new GmailClient({}, credentials, {
    async transport(request) {
      expect(request.method).toBe('GET');
      expect(request.headers?.Authorization).toBe('Bearer synthetic-token');
      const url = new URL(request.url);
      const path = url.pathname.replace(/^\/gmail\/v1\/users\/me/, '');
      requests.push(path);
      const response = (data: unknown) => ({ status: 200, headers: {}, body: Buffer.from(JSON.stringify(data)) });
      switch (path) {
        case '/messages':
          expect(url.searchParams.getAll('labelIds')).toEqual(['INBOX', 'UNREAD']);
          expect(url.searchParams.get('q')).toBe('is:unread');
          if (requests.length === 1) return { status: 429, headers: { 'retry-after': '0' }, body: Buffer.alloc(0) };
          return response({ messages: [{ id: 'message-1', threadId: 'thread-1' }], nextPageToken: 'next==' });
        case '/threads': return response({ threads: [{ id: 'thread-1', snippet: 'One message' }] });
        case '/threads/thread-1':
          expect(url.searchParams.get('format')).toBe('full');
          return response(thread);
        case '/labels': return response({ labels: [label] });
        case '/labels/INBOX': return response(label);
        default: throw new Error('unexpected Gmail fixture route');
      }
    },
  });
  const connection = new GmailConnection(gmail, reference);
  const messages = new MailboxMessageSearchFlow(connection);
  const threads = new MailboxThreadSearchFlow(connection);
  const oneThread = new MailboxThreadReadFlow(connection);
  const allLabels = new MailboxLabelListFlow(connection);
  const oneLabel = new MailboxLabelReadFlow(connection);
  const registry = new Registry([messages, threads, oneThread, allLabels, oneLabel]);
  const directory = await mkdtemp(join(tmpdir(), 'gmail-mailbox-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 15_000 });
    const run = async <Input, Output>(flow: Flow<Input>, input: Input): Promise<Output> => {
      const id = `gmail-mailbox-ts-${randomUUID()}`;
      await client.startFlow(flow, id, input);
      const result = await client.waitForFlow(id, 25_000);
      expect(result.status, result.errorMessage).toBe('completed');
      return result.singleOutput<Output>();
    };
    const page: MessagesPage = await run(messages, { query: 'is:unread', labelIds: ['INBOX', 'UNREAD'] });
    expect(page).toEqual({ messages: [{ id: 'message-1', threadId: 'thread-1' }], nextPageToken: 'next==', resultSizeEstimate: 0 });
    const threadPage: ThreadsPage = await run(threads, {});
    expect(threadPage.threads?.[0]?.id).toBe('thread-1');
    const decoded: Thread = await run(oneThread, { threadId: 'thread-1' });
    expect(decoded.messages?.[0]?.textBody).toBe('hello');
    const listed: LabelsList = await run(allLabels, {});
    expect(listed.labels).toEqual([label]);
    const found: Label = await run(oneLabel, { labelId: 'INBOX' });
    expect(found).toEqual(label);
    expect(requests).toEqual(['/messages', '/messages', '/threads', '/threads/thread-1', '/labels', '/labels/INBOX']);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 45_000);
