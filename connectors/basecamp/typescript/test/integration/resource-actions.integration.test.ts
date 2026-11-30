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
import { BasecampClient, parseExactIntegerJSON } from '@superdurable/connector-basecamp';
import {
  newConnection,
  UpdateTodoInputSchema,
  UpdateScheduleEntryInputSchema,
} from '@superdurable/connector-basecamp';
import { UpdateTodoFlow } from '../../examples/accounts/update-todo.js';
import { UpdateScheduleEntryFlow } from '../../examples/accounts/update-schedule-entry.js';
import { ResourceActionFlow } from '../../examples/accounts/resource-actions.js';
const ConnectionName = 'basecamp';

it('applies every resource action and retries a 503 through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  interface Exchange {
    status: number;
    body: string;
    method: string;
    path: string;
    requestHeaders: Record<string, string[]>;
    requestBody?: unknown;
  }
  interface Case {
    name: string;
    operation: string;
    input: { accountId: string; position?: number | { rawJSON: string }; parentId?: string } & Record<
      string,
      unknown
    >;
    expected: { output: unknown };
    exchanges: Exchange[];
  }
  const fixture =
    process.env.CONNECTOR_CONFORMANCE_FIXTURE ??
    new URL('../../../../../conformance/connectors/basecamp/scenarios.json', import.meta.url);
  const records = parseExactIntegerJSON(await readFile(fixture, 'utf8')) as { scenarios: Case[] };
  const operations = [
    'updateTodo',
    'updateScheduleEntry',
    'updateProject',
    'updateTodoList',
    'updateMessage',
    'publishMessage',
    'grantProjectAccess',
    'revokeProjectAccess',
    'archiveProject',
    'unarchiveProject',
    'trashProject',
    'pinMessage',
    'unpinMessage',
    'trashMessage',
    'completeTodo',
    'uncompleteTodo',
    'trashTodo',
    'trashTodoList',
    'trashScheduleEntry',
    'repositionTodo',
    'repositionTodoList',
  ];
  const cases = records.scenarios.filter(
    (item) =>
      operations.includes(item.operation) &&
      [
        item.operation + '-success',
        item.operation + '-maximum-position',
        item.operation + '-large-person',
        item.operation + '-clear-lists',
        item.operation + '-preserve-people',
        item.operation + '-full-record',
      ].includes(item.name),
  );
  expect(new Set(cases.map((c) => c.operation))).toEqual(new Set(operations));
  let expected: Exchange;
  let requests = 0;
  const server = createServer(async (request, response) => {
    const chunks: Buffer[] = [];
    for await (const chunk of request) chunks.push(Buffer.from(chunk));
    const body = Buffer.concat(chunks).toString();
    try {
      expect(request.method).toBe(expected.method);
      expect(request.url).toBe(expected.path);
      for (const [name, values] of Object.entries(expected.requestHeaders))
        expect(request.headers[name.toLowerCase()]).toBe(values[0]);
      expect(request.headers['idempotency-key']).toBeUndefined();
      expect(body ? parseExactIntegerJSON(body) : undefined).toEqual(expected.requestBody);
      if (++requests === 1) response.writeHead(503).end();
      else response.writeHead(expected.status).end(expected.body);
    } catch {
      response.writeHead(400).end('{"error":"request differs from Go recording"}');
    }
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Accounts fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-basecamp-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new BasecampClient(
    { apiBaseUrl: `http://127.0.0.1:${address.port}` },
    {
      resolve: async () => ({
        oauthClientId: 'synthetic-client',
        oauthClientSecret: new SecretString('synthetic-secret'),
        accessToken: new SecretString('test-basecamp-token'),
        refreshToken: new SecretString('synthetic-refresh'),
      }),
    },
  );
  const connection = newConnection(provider, { provider: 'basecamp', name: ConnectionName });
  const flow = new ResourceActionFlow(connection);
  const todo = new UpdateTodoFlow(connection),
    entry = new UpdateScheduleEntryFlow(connection);
  const registry = new Registry([flow, todo, entry]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    for (const item of cases) {
      requests = 0;
      expected = item.exchanges[0]!;
      const resourceKey = ['projectId', 'messageId', 'todoId', 'todoListId', 'entryId'].find(
        (key) => key in item.input,
      )!;
      const resourceId = item.input[resourceKey] as string;
      const position = item.input.position;
      const flowId = 'basecamp-action-ts-' + randomUUID();
      if (item.operation === 'updateTodo')
        await client.startFlow(todo, flowId, UpdateTodoInputSchema.parse(item.input));
      else if (item.operation === 'updateScheduleEntry')
        await client.startFlow(entry, flowId, UpdateScheduleEntryInputSchema.parse(item.input));
      else
        await client.startFlow(flow, flowId, {
          operation: item.operation,
          accountId: item.input.accountId,
          resourceId,
          position: typeof position === 'object' ? position.rawJSON : String(position ?? ''),
          parentId: item.input.parentId ?? '',
          personId: String(item.input.personId ?? ''),
          name: String(item.input.name ?? ''),
          description: String(item.input.description ?? ''),
          subject: String(item.input.subject ?? ''),
          content: String(item.input.content ?? ''),
        });
      const result = await client.waitForFlow(flowId, 30_000);
      expect(result.status, result.errorMessage).toBe('completed');
      expect(result.singleOutput()).toEqual(item.expected.output);
      expect(requests).toBe(2);
    }
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}, 120_000);
