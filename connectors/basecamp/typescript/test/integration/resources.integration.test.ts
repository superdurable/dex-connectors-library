// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { BasecampClient } from '../../src/client.js';
import { newConnection } from '../../src/index.js';
import { ResourceFlow } from '../../examples/accounts/resources.js';
const ConnectionName = 'basecamp';

it('reads every account resource and retries a 503 through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  interface Case {
    name: string; operation: string; input: {accountId: string} & Record<string, string>;
    expected: {output: unknown}; exchanges: {path: string; body: string}[];
  }
  const fixture = new URL('../../../../../conformance/connectors/basecamp/scenarios.json', import.meta.url);
  const records = JSON.parse(await readFile(fixture, 'utf8')) as {scenarios: Case[]};
  const operations = ["listProjects", "getProject", "listTodos", "getTodo", "listPeople", "listProjectPeople", "getPerson", "listTodoLists", "getTodoList", "listMessages", "getMessage", "listScheduleEntries", "getScheduleEntry"];
  const cases = records.scenarios.filter(item => operations.includes(item.operation) && item.name === item.operation + '-success');
  expect(cases).toHaveLength(operations.length);
  const responses = new Map(cases.map(item => [item.exchanges[0]!.path, item.exchanges[0]!.body]));
  const requests: string[] = [];
  const server = createServer((request, response) => {
    const path = request.url ?? '';
    const body = responses.get(path);
    if (request.headers.authorization !== 'Bearer synthetic-basecamp-token' || !body) {
      response.writeHead(403).end(); return;
    }
    const retry = path.endsWith('/projects.json') && !requests.includes(path);
    requests.push(path);
    if (retry) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(body);
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Accounts fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-basecamp-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new BasecampClient({ apiBaseUrl: `http://127.0.0.1:${address.port}` }, {
    resolve: async () => ({ oauthClientId: 'synthetic-client', oauthClientSecret: new SecretString('synthetic-secret'), accessToken: new SecretString('synthetic-basecamp-token'), refreshToken: new SecretString('synthetic-refresh') }),
  });
  const connection = newConnection(provider, { provider: 'basecamp', name: ConnectionName });
  const flow = new ResourceFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await Promise.all(cases.map(async item => {
      const flowId = `basecamp-resource-ts-${randomUUID()}`;
      const resourceId = Object.entries(item.input).find(([key]) => key !== 'accountId')?.[1];
      await client.startFlow(flow, flowId, { operation: item.operation, accountId: item.input.accountId, resourceId });
      const result = await client.waitForFlow(flowId, 60_000);
      expect(result.status, result.errorMessage).toBe('completed');
      expect(result.singleOutput()).toEqual(item.expected.output);
    }));
    expect(requests.sort()).toEqual([...responses.keys(), [...responses.keys()].find(path => path.endsWith('/projects.json'))!].sort());
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
