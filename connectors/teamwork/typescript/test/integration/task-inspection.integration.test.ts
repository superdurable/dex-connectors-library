// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { TeamworkClient } from '../../src/client.js';
import { newConnection, ListTasksInputSchema, CreateTaskInputSchema, UpdateTaskInputSchema, DeleteTaskInputSchema, ListProjectsInputSchema, GetProjectInputSchema, CreateProjectInputSchema, UpdateProjectInputSchema, type TaskSummary, type Credentials } from '../../src/index.js';
import { ConnectionName, TaskInspectionFlow } from '../../examples/task-inspection/flow.js';
import { ListTasksFlow, CreateTaskFlow, UpdateTaskFlow, DeleteTaskFlow, ListProjectsFlow, GetProjectFlow, CreateProjectFlow, UpdateProjectFlow } from '../../examples/task-inspection/operations.js';

it('retries a provider 503 and persists the task through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const taskId = '12345';
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Basic c2FtcGxlLXRlYW13b3JrLWFwaS10b2tlbjo=') { response.writeHead(401).end(); return; }
    if (request.url !== `/projects/api/v3/tasks/${encodeURIComponent(taskId)}.json`) { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({
      task: { id: 12345, status: 'pending', name: 'Review launch' },
    }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Teamwork fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-teamwork-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { apiToken: new SecretString('sample-teamwork-api-token') };
  const provider = new TeamworkClient({ baseUrl: `http://127.0.0.1:${address.port}` }, {
    resolve: async () => credentials,
  });
  const connection = newConnection(provider, { provider: 'teamwork', name: ConnectionName });
  const flow = new TaskInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `teamwork-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { taskId });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<TaskSummary>().id).toBe(taskId);
    expect(result.singleOutput<TaskSummary>().status).toBe('pending');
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
    method: string;
    status: number;
    requestBody?: unknown;
    requestHeaders: Record<string, string[]>;
  }[];
  expected: { output: unknown };
}

it('runs all Teamwork operation Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../conformance/connectors/teamwork/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const operations = new Set(['listTasks', 'createTask', 'updateTask', 'deleteTask', 'listProjects', 'getProject', 'createProject', 'updateProject']);
  const cases = new Map(scenarios.filter(scenario =>
    operations.has(scenario.operation) && scenario.name === scenario.operation + '-success',
  ).map(scenario => [
    'Teamwork' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  const received: string[] = [];
  const provider = new TeamworkClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ apiToken: new SecretString('sample-teamwork-api-token') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${url.pathname}`;
      const response = replies.get(target);
      if (!response) throw new Error('no Go fixture for ' + url.pathname);
      for (const [header, values] of Object.entries(response.requestHeaders)) expect(request.headers?.[header]).toBe(values[0]);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body: unknown = request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined;
      expect(body).toEqual(response.requestBody);
      received.push(target);
      if (target === 'POST /projects/api/v3/tasklists/321/tasks.json' && received.filter(item => item === target).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'teamwork', name: ConnectionName });
  const listTasks = new ListTasksFlow(connection);
  const createTask = new CreateTaskFlow(connection);
  const updateTask = new UpdateTaskFlow(connection);
  const deleteTask = new DeleteTaskFlow(connection);
  const listProjects = new ListProjectsFlow(connection);
  const getProject = new GetProjectFlow(connection);
  const createProject = new CreateProjectFlow(connection);
  const updateProject = new UpdateProjectFlow(connection);
  const registry = new Registry([
    listTasks,
    createTask,
    updateTask,
    deleteTask,
    listProjects,
    getProject,
    createProject,
    updateProject,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-teamwork-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, listTasks, ListTasksInputSchema.parse, cases);
    await verifyResourceFlow(client, createTask, CreateTaskInputSchema.parse, cases);
    await verifyResourceFlow(client, updateTask, UpdateTaskInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteTask, DeleteTaskInputSchema.parse, cases);
    await verifyResourceFlow(client, listProjects, ListProjectsInputSchema.parse, cases);
    await verifyResourceFlow(client, getProject, GetProjectInputSchema.parse, cases);
    await verifyResourceFlow(client, createProject, CreateProjectInputSchema.parse, cases);
    await verifyResourceFlow(client, updateProject, UpdateProjectInputSchema.parse, cases);
    expect(received.sort()).toEqual([...replies.keys(), 'POST /projects/api/v3/tasklists/321/tasks.json'].sort());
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
  const flowId = 'teamwork-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
