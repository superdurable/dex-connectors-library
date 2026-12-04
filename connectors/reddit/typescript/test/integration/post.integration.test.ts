// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { RedditClient } from '../../src/client.js';
import { newConnection, type Post, GetUserInputSchema, GetSubredditInputSchema, GetSubredditRulesInputSchema, SearchSubredditsInputSchema, ListSubredditsInputSchema, ListPostCommentsInputSchema } from '../../src/index.js';
import { ConnectionName, PostFlow } from '../../examples/post/flow.js';
import {
  GetUserFlow,
  GetSubredditFlow,
  GetSubredditRulesFlow,
  SearchSubredditsFlow,
  ListSubredditsFlow,
  ListPostCommentsFlow,
} from '../../examples/post/operations.js';

it('retries a provider 503 and persists post through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Bearer synthetic-reddit-token') { response.writeHead(401).end(); return; }
    const requestURL = new URL(request.url ?? '', 'http://127.0.0.1');
    if (requestURL.pathname !== '/api/info' || requestURL.searchParams.get('id') !== 't3_abc123' || requestURL.searchParams.get('raw_json') !== '1') { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({ kind: 'Listing', data: { children: [{ kind: 't3', data: { name: 't3_abc123', title: 'Example post', subreddit: 'example', permalink: '/r/example/comments/abc123/example_post/', score: 42 } }] } }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Post fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-reddit-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new RedditClient({ redditUsername: 'example', baseUrl: `http://127.0.0.1:${address.port}` }, {
    resolve: async () => ({ oauthClientId: 'synthetic-client', oauthClientSecret: new SecretString('synthetic-secret'), accessToken: new SecretString('synthetic-reddit-token'), refreshToken: new SecretString('synthetic-refresh') }),
  });
  const connection = newConnection(provider, { provider: 'reddit', name: ConnectionName });
  const flow = new PostFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `reddit-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { postId: 't3_abc123' });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<Post>().id).toBe('t3_abc123');
    expect(attempts).toBe(2);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);

interface ResourceScenario {
  name: string;
  operation: string;
  input: unknown;
  exchanges: {
    path: string;
    query?: Record<string, string[]>;
    body: string;
  }[];
  expected: { output: unknown };
}

it('runs all new Reddit read Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../conformance/connectors/reddit/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const cases = new Map(scenarios.filter(scenario =>
    [scenario.operation + '-found', scenario.operation + '-listed', scenario.operation + '-searched'].includes(scenario.name),
  ).map(scenario => [
    'Reddit' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => [scenario.exchanges[0]!.path, scenario.exchanges[0]!]));
  let commentAttempts = 0;
  const provider = new RedditClient({ baseUrl: 'http://127.0.0.1:12345', redditUsername: 'example' }, {
    resolve: async () => ({
      oauthClientId: 'synthetic-client',
      oauthClientSecret: new SecretString('synthetic-secret'),
      accessToken: new SecretString('synthetic-reddit-token'),
      refreshToken: new SecretString('synthetic-refresh'),
    }),
  }, {
    send: async request => {
      expect(request.headers?.Authorization).toBe('Bearer synthetic-reddit-token');
      const url = new URL(request.url);
      const response = replies.get(url.pathname);
      if (!response) throw new Error('no Go fixture for ' + url.pathname);
      expect(Object.fromEntries(url.searchParams)).toEqual(Object.fromEntries(
        Object.entries(response.query ?? {}).map(([name, values]) => [name, values[0]]),
      ));
      if (url.pathname.startsWith('/comments/') && ++commentAttempts === 1)
        return { status: 503, headers: {}, body: new Uint8Array() };
      return { status: 200, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'reddit', name: ConnectionName });
  const getUser = new GetUserFlow(connection);
  const getSubreddit = new GetSubredditFlow(connection);
  const getSubredditRules = new GetSubredditRulesFlow(connection);
  const searchSubreddits = new SearchSubredditsFlow(connection);
  const listSubreddits = new ListSubredditsFlow(connection);
  const listPostComments = new ListPostCommentsFlow(connection);
  const registry = new Registry([
    getUser,
    getSubreddit,
    getSubredditRules,
    searchSubreddits,
    listSubreddits,
    listPostComments,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-reddit-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, getUser, GetUserInputSchema.parse, cases);
    await verifyResourceFlow(client, getSubreddit, GetSubredditInputSchema.parse, cases);
    await verifyResourceFlow(client, getSubredditRules, GetSubredditRulesInputSchema.parse, cases);
    await verifyResourceFlow(client, searchSubreddits, SearchSubredditsInputSchema.parse, cases);
    await verifyResourceFlow(client, listSubreddits, ListSubredditsInputSchema.parse, cases);
    await verifyResourceFlow(client, listPostComments, ListPostCommentsInputSchema.parse, cases);
    expect(commentAttempts).toBe(2);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyResourceFlow<Input>(
  client: Client, flow: Flow<Input>, parse: (input: unknown) => Input, cases: Map<string, ResourceScenario>,
): Promise<void> {
  const scenario = cases.get(flow.getFlowType());
  if (!scenario) throw new Error('no Go fixture for ' + flow.getFlowType());
  const flowId = 'reddit-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
