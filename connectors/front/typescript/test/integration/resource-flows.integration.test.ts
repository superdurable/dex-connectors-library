// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { FrontClient } from '../../src/client.js';
import {
  newConnection,
  GetContactInputSchema,
  ListContactsInputSchema,
  ListInboxesInputSchema,
  ListTagsInputSchema,
  ListTeammatesInputSchema,
  GetMessageInputSchema,
  ListConversationMessagesInputSchema,
  ListConversationCommentsInputSchema,
  SendNewMessageInputSchema,
} from '../../src/index.js';
import { ConnectionName } from '../../examples/find-contact/flow/workflow.js';
import {
  GetContactFlow,
  ListContactsFlow,
  ListInboxesFlow,
  ListTagsFlow,
  ListTeammatesFlow,
  GetMessageFlow,
  ListConversationMessagesFlow,
  ListConversationCommentsFlow,
  SendNewMessageFlow,
} from '../../examples/find-contact/operations.js';

interface ResourceScenario {
  name: string;
  operation: string;
  input: unknown;
  expected: { output: unknown };
  exchanges: {
    method: string;
    path: string;
    query?: Record<string, string[]>;
    requestHeaders: Record<string, string[]>;
    requestBody?: unknown;
    status: number;
    headers: Record<string, string[]>;
    body: string;
  }[];
}

it('runs Front resource Flows through a Dex Worker and retries a send', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/front/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'getContact-found',
    'listContacts-nextPage',
    'listInboxes-listed',
    'listTags-nextPage',
    'listTeammates-listed',
    'getMessage-found',
    'listConversationMessages-nextPage',
    'listConversationComments-listed',
    'sendNewMessage-success',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  const sendTarget = 'POST /channels/alt:address:support@example.com/messages';
  const received: string[] = [];
  const provider = new FrontClient({}, {
    resolve: async () => ({ apiToken: new SecretString('front-unit-test-token-0123456789') }),
  }, {
    apiBaseURL: 'http://127.0.0.1:12345',
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${decodeURIComponent(url.pathname)}`;
      const response = replies.get(target);
      if (!response) throw new Error('no Front fixture for ' + url.pathname);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body: unknown = request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined;
      expect(body).toEqual(response.requestBody);
      received.push(target);
      if (target === sendTarget && received.filter(item => item === target).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'front', name: ConnectionName });
  const getContact = new GetContactFlow(connection);
  const listContacts = new ListContactsFlow(connection);
  const listInboxes = new ListInboxesFlow(connection);
  const listTags = new ListTagsFlow(connection);
  const listTeammates = new ListTeammatesFlow(connection);
  const getMessage = new GetMessageFlow(connection);
  const listConversationMessages = new ListConversationMessagesFlow(connection);
  const listConversationComments = new ListConversationCommentsFlow(connection);
  const sendNewMessage = new SendNewMessageFlow(connection);
  const registry = new Registry([
    getContact,
    listContacts,
    listInboxes,
    listTags,
    listTeammates,
    getMessage,
    listConversationMessages,
    listConversationComments,
    sendNewMessage,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-front-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, getContact, GetContactInputSchema.parse, cases.get('getContact')!);
    await verifyFlow(client, listContacts, ListContactsInputSchema.parse, cases.get('listContacts')!);
    await verifyFlow(client, listInboxes, ListInboxesInputSchema.parse, cases.get('listInboxes')!);
    await verifyFlow(client, listTags, ListTagsInputSchema.parse, cases.get('listTags')!);
    await verifyFlow(client, listTeammates, ListTeammatesInputSchema.parse, cases.get('listTeammates')!);
    await verifyFlow(client, getMessage, GetMessageInputSchema.parse, cases.get('getMessage')!);
    await verifyFlow(client, listConversationMessages, ListConversationMessagesInputSchema.parse, cases.get('listConversationMessages')!);
    await verifyFlow(client, listConversationComments, ListConversationCommentsInputSchema.parse, cases.get('listConversationComments')!);
    await verifyFlow(client, sendNewMessage, SendNewMessageInputSchema.parse, cases.get('sendNewMessage')!);
    expect(received.sort()).toEqual([...replies.keys(), sendTarget].sort());
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario) {
  const flowID = `front-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
