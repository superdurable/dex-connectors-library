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
  CreateProjectInputSchema,
  CreateTodoListInputSchema,
  CreateTodoInputSchema,
  CreateMessageInputSchema,
  CreateScheduleEntryInputSchema,
  EnrollPersonInputSchema,
} from '@superdurable/connector-basecamp';
import { CreateProjectFlow } from '../../examples/accounts/create-project.js';
import { CreateTodoListFlow } from '../../examples/accounts/create-todo-list.js';
import { CreateTodoFlow } from '../../examples/accounts/create-todo.js';
import { CreateMessageFlow } from '../../examples/accounts/create-message.js';
import { CreateScheduleEntryFlow } from '../../examples/accounts/create-schedule-entry.js';
import { EnrollPersonFlow } from '../../examples/accounts/enroll-person.js';
const ConnectionName = 'basecamp';

it('creates Basecamp resources with persisted send caps through real Dex', async () => {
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
    'createProject',
    'createTodoList',
    'createTodo',
    'createMessage',
    'createScheduleEntry',
    'enrollPerson',
  ];
  const cases = records.scenarios.filter(
    (c) =>
      operations.includes(c.operation) &&
      ([
        '-success',
        '-no-subscribers',
        '-default-subscribers',
        '-no-participants',
        '-default-participants',
        '-no-notifications',
        '-large-project',
      ].some((suffix) => c.name.endsWith(suffix)) ||
        ['createProject-cap-reached', 'createTodo-cap-reached'].includes(c.name)),
  );
  expect(new Set(cases.map((c) => c.operation))).toEqual(new Set(operations));
  let expected: Exchange;
  let requests = 0;
  let exhaustBudget = false;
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
      requests++;
      if (exhaustBudget) response.writeHead(500).end();
      else if (requests === 1) response.writeHead(503).end();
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
  const createProject = new CreateProjectFlow(connection, 2);
  const createTodoList = new CreateTodoListFlow(connection);
  const createTodo = new CreateTodoFlow(connection);
  const createMessage = new CreateMessageFlow(connection);
  const createScheduleEntry = new CreateScheduleEntryFlow(connection);
  const enrollPerson = new EnrollPersonFlow(connection);
  const registry = new Registry([
    createProject,
    createTodoList,
    createTodo,
    createMessage,
    createScheduleEntry,
    enrollPerson,
  ]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    for (const item of cases) {
      requests = 0;
      expected = item.exchanges[0]!;
      const flowId = 'basecamp-create-ts-' + randomUUID();
      exhaustBudget = item.name.endsWith('-cap-reached');
      switch (item.operation) {
        case 'createProject':
          await client.startFlow(createProject, flowId, CreateProjectInputSchema.parse(item.input));
          break;
        case 'createTodoList':
          await client.startFlow(createTodoList, flowId, CreateTodoListInputSchema.parse(item.input));
          break;
        case 'createTodo':
          await client.startFlow(createTodo, flowId, CreateTodoInputSchema.parse(item.input));
          break;
        case 'createMessage':
          await client.startFlow(createMessage, flowId, CreateMessageInputSchema.parse(item.input));
          break;
        case 'createScheduleEntry':
          await client.startFlow(
            createScheduleEntry,
            flowId,
            CreateScheduleEntryInputSchema.parse(item.input),
          );
          break;
        case 'enrollPerson':
          await client.startFlow(enrollPerson, flowId, EnrollPersonInputSchema.parse(item.input));
          break;
        default:
          throw new Error('unregistered creation Flow');
      }
      const result = await client.waitForFlow(flowId, 30_000);
      if (exhaustBudget) {
        expect(result.status, result.errorMessage).toBe('failed');
        expect(result.errorMessage).toMatch(/uncertain/i);
        expect(requests).toBe(item.operation === 'createProject' ? 2 : 3);
        continue;
      }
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
