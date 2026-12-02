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
import { WordPressClient } from '../../src/client.js';
import {
  newConnection,
  exactIntegerJSONCodec,
  parseExactIntegerJSON,
  UpdatePostInputSchema,
  DeletePostInputSchema,
  CreatePageInputSchema,
  GetPageInputSchema,
  ListPagesInputSchema,
  UpdatePageInputSchema,
  DeletePageInputSchema,
  GetUserInputSchema,
  ListUsersInputSchema,
  UpdateUserInputSchema,
} from '../../src/index.js';
import { ConnectionName } from '../../examples/provider-operations/post-creation-flow.js';
import {
  UpdatePostFlow,
  DeletePostFlow,
  CreatePageFlow,
  GetPageFlow,
  ListPagesFlow,
  UpdatePageFlow,
  DeletePageFlow,
  GetUserFlow,
  ListUsersFlow,
  UpdateUserFlow,
} from '../../examples/provider-operations/operations.js';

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

it('runs WordPress resource Flows through a Dex Worker and retries a create', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/wordpress/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'updatePost-success',
    'deletePost-success',
    'createPage-success',
    'getPage-exactID',
    'listPages-success',
    'updatePage-success',
    'deletePage-success',
    'getUser-success',
    'listUsers-success',
    'updateUser-success',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  const createTarget = 'POST /wp-json/wp/v2/pages';
  const received: string[] = [];
  const provider = new WordPressClient({ siteUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ username: 'editor', applicationPassword: new SecretString('synthetic test password') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${decodeURIComponent(url.pathname)}`;
      const response = replies.get(target);
      if (!response) throw new Error('no WordPress fixture for ' + url.pathname);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body: unknown = request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined;
      expect(body).toEqual(response.requestBody);
      expect(headers.get('idempotency-key')).toBeUndefined();
      received.push(target);
      if (target === createTarget && received.filter(item => item === target).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'wordpress', name: ConnectionName });
  const updatePost = new UpdatePostFlow(connection);
  const deletePost = new DeletePostFlow(connection);
  const createPage = new CreatePageFlow(connection);
  const getPage = new GetPageFlow(connection);
  const listPages = new ListPagesFlow(connection);
  const updatePage = new UpdatePageFlow(connection);
  const deletePage = new DeletePageFlow(connection);
  const getUser = new GetUserFlow(connection);
  const listUsers = new ListUsersFlow(connection);
  const updateUser = new UpdateUserFlow(connection);
  const registry = new Registry([
    updatePost,
    deletePost,
    createPage,
    getPage,
    listPages,
    updatePage,
    deletePage,
    getUser,
    listUsers,
    updateUser,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-wordpress-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, updatePost, UpdatePostInputSchema.parse, cases.get('updatePost')!);
    await verifyFlow(client, deletePost, DeletePostInputSchema.parse, cases.get('deletePost')!);
    await verifyFlow(client, createPage, CreatePageInputSchema.parse, cases.get('createPage')!);
    await verifyFlow(client, getPage, GetPageInputSchema.parse, cases.get('getPage')!);
    await verifyFlow(client, listPages, ListPagesInputSchema.parse, cases.get('listPages')!);
    await verifyFlow(client, updatePage, UpdatePageInputSchema.parse, cases.get('updatePage')!);
    await verifyFlow(client, deletePage, DeletePageInputSchema.parse, cases.get('deletePage')!);
    await verifyFlow(client, getUser, GetUserInputSchema.parse, cases.get('getUser')!);
    await verifyFlow(client, listUsers, ListUsersInputSchema.parse, cases.get('listUsers')!);
    await verifyFlow(client, updateUser, UpdateUserInputSchema.parse, cases.get('updateUser')!);
    expect(received.sort()).toEqual([...replies.keys(), createTarget].sort());
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario) {
  const flowID = `wordpress-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput(exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
}
