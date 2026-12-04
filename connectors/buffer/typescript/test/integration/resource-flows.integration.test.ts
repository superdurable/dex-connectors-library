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
import { BufferClient } from '../../src/client.js';
import { exactIntegerJSONCodec, parseExactIntegerJSON, newConnection, CreateIdeaInputSchema, CreatePostInputSchema, CreateScheduledPostInputSchema, DeletePostInputSchema, EditPostInputSchema, GetPostInputSchema, ListChannelsInputSchema, ListIdeasInputSchema, ListOrganizationsInputSchema, ListPostsInputSchema, PublishPostNowInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/channel-read/flow.js';
import { CreateIdeaFlow, ListIdeasFlow, ListOrganizationsFlow, ListChannelsFlow, GetPostFlow, ListPostsFlow, CreatePostFlow, CreateScheduledPostFlow, PublishPostNowFlow, EditPostFlow, DeletePostFlow } from '../../examples/channel-read/operations.js';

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

it('runs Buffer resource Flows through a Dex Worker and retries creation', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/buffer/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set(
[
    "createIdea-success",
    "listIdeas-success",
    "listOrganizations-success",
    "listChannels-success",
    "getPost-success",
    "listPosts-success",
    "createPost-media",
    "createScheduledPost-media",
    "publishPostNow-media",
    "editPost-media",
    "deletePost-success"
]
  );
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [requestKey(exchange.requestBody), exchange];
  }));
  const retryTarget = requestKey(cases.get('createIdea')!.exchanges[0]!.requestBody);
  const received: string[] = [];
  const provider = new BufferClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ apiKey: new SecretString('sample-api-key') }),
  }, {
    send: async request => {
      const body = request.body ? parseExactIntegerJSON(Buffer.from(request.body).toString()) : undefined;
      const target = requestKey(body);
      const response = replies.get(target);
      if (!response) throw new TypeError('no Buffer fixture for this GraphQL request');
      expect(request.method).toBe('POST');
      expect(new URL(request.url).pathname).toBe('/');
      expect(body).toEqual(response.requestBody);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      expect(headers.get('idempotency-key')).toBeUndefined();
      received.push(target);
      if (retryTarget === target && received.filter(item => item === target).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'buffer', name: ConnectionName });
  const createIdea = new CreateIdeaFlow(connection);
  const listIdeas = new ListIdeasFlow(connection);
  const listOrganizations = new ListOrganizationsFlow(connection);
  const listChannels = new ListChannelsFlow(connection);
  const getPost = new GetPostFlow(connection);
  const listPosts = new ListPostsFlow(connection);
  const createPost = new CreatePostFlow(connection);
  const createScheduledPost = new CreateScheduledPostFlow(connection);
  const publishPostNow = new PublishPostNowFlow(connection);
  const editPost = new EditPostFlow(connection);
  const deletePost = new DeletePostFlow(connection);
  const registry = new Registry([createIdea, listIdeas, listOrganizations, listChannels, getPost, listPosts, createPost, createScheduledPost, publishPostNow, editPost, deletePost]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-buffer-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, createIdea, CreateIdeaInputSchema.parse, cases.get('createIdea')!);
    await verifyFlow(client, listIdeas, ListIdeasInputSchema.parse, cases.get('listIdeas')!);
    await verifyFlow(client, listOrganizations, ListOrganizationsInputSchema.parse, cases.get('listOrganizations')!);
    await verifyFlow(client, listChannels, ListChannelsInputSchema.parse, cases.get('listChannels')!);
    await verifyFlow(client, getPost, GetPostInputSchema.parse, cases.get('getPost')!);
    await verifyFlow(client, listPosts, ListPostsInputSchema.parse, cases.get('listPosts')!);
    await verifyFlow(client, createPost, CreatePostInputSchema.parse, cases.get('createPost')!);
    await verifyFlow(client, createScheduledPost, CreateScheduledPostInputSchema.parse, cases.get('createScheduledPost')!);
    await verifyFlow(client, publishPostNow, PublishPostNowInputSchema.parse, cases.get('publishPostNow')!);
    await verifyFlow(client, editPost, EditPostInputSchema.parse, cases.get('editPost')!);
    await verifyFlow(client, deletePost, DeletePostInputSchema.parse, cases.get('deletePost')!);
    expect(received.sort()).toEqual([...replies.keys(), retryTarget].sort());
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario) {
  const flowID = `buffer-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput(exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
}

function requestKey(value: unknown): string {
  const body = value as { query: string; variables: { input?: { mode?: string } } };
  return JSON.stringify([body.query, body.variables.input?.mode ?? '']);
}
