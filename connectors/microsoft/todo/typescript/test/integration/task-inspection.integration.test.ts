// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { SecretString, StaticCredentialProvider } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { MicrosoftTodoClient } from '../../src/client.js';
import { newConnection, type Credentials } from '../../src/index.js';
import { ConnectionName, TaskListsInspectionFlow } from '../../examples/task-inspection/lists-flow.js';
import { TasksInspectionFlow } from '../../examples/task-inspection/tasks-flow.js';

import { GetTaskListFlow } from '../../examples/task-inspection/get-task-list-flow.js';
import { GetTaskFlow } from '../../examples/task-inspection/get-task-flow.js';
import { ListLinkedResourcesFlow } from '../../examples/task-inspection/list-linked-resources-flow.js';
import { GetLinkedResourceFlow } from '../../examples/task-inspection/get-linked-resource-flow.js';
import { loadScenarios } from '../../../../../../conformance/runners/typescript/connector_scenarios.js';

it('runs all To Do Queries and retries a 503 for each through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const successful = new Map(loadScenarios(new URL('../../../../../../conformance/connectors/microsoft/todo/scenarios.json', import.meta.url))
    .filter(scenario => ['listed', 'retrieved'].includes(scenario.expected.branch))
    .map(scenario => {
      const exchange = scenario.exchanges[0];
      if (!exchange) throw new Error('missing successful Graph exchange');
      return ['/v1.0' + exchange.path, exchange] as const;
    }));
  const requests = new Map<string, number>();
  const credentials: Credentials = {
    oauthClientId: 'sample-client-id', oauthClientSecret: new SecretString('sample-client-secret'),
    accessToken: new SecretString('sample-access-token'), refreshToken: new SecretString('sample-refresh-token'),
  };
  const provider = new MicrosoftTodoClient({}, new StaticCredentialProvider([[{ provider: 'microsoft', name: ConnectionName }, credentials]]), {
    send: async request => {
      const path = new URL(request.url).pathname;
      const exchange = successful.get(path);
      if (!exchange) throw new Error('unexpected Graph request');
      expect(request.method).toBe(exchange.method);
      expect(request.headers).toEqual(Object.fromEntries(
        Object.entries(exchange.requestHeaders ?? {}).map(([name, values]) => [name, values[0]]),
      ));
      const count = (requests.get(path) ?? 0) + 1;
      requests.set(path, count);
      if (count === 1) return { status: 503, headers: {}, body: new Uint8Array() };
      return { status: exchange.status ?? 200, headers: {}, body: new TextEncoder().encode(exchange.body ?? '') };
    },
  });
  const connection = newConnection(provider, { provider: 'microsoft', name: ConnectionName });
  const listFlow = new TaskListsInspectionFlow(connection);
  const taskFlow = new TasksInspectionFlow(connection);
  const taskList = { id: 'sample-list-1', displayName: 'Tasks' };
  const task = { id: 'sample-task-1', title: 'Review request', status: 'notStarted' };
  const linkedResource = {
    id: 'sample-resource-1', displayName: 'Source item', applicationName: 'Example',
    externalId: 'item-1', webUrl: 'https://example.com/item-1',
  };
  const taskInput = { listId: taskList.id, taskId: task.id };
  const getTaskList = new GetTaskListFlow(connection);
  const getTask = new GetTaskFlow(connection);
  const listLinkedResources = new ListLinkedResourcesFlow(connection);
  const getLinkedResource = new GetLinkedResourceFlow(connection);
  const registry = new Registry([listFlow, taskFlow, getTaskList, getTask, listLinkedResources, getLinkedResource]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-microsoft-todo-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  async function verify<Input>(flow: import('@superdurable/dex').Flow<Input>, input: Input, output: unknown) {
    const id = `todo-ts-${flow.getFlowType()}-${randomUUID()}`;
    await client.startFlow(flow, id, input);
    const result = await client.waitForFlow(id, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(output);
  }

  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(listFlow, {}, { lists: [taskList] });
    await verify(taskFlow, { listId: taskList.id }, { tasks: [task] });
    await verify(getTaskList, { listId: taskList.id }, taskList);
    await verify(getTask, taskInput, task);
    await verify(listLinkedResources, taskInput, { resources: [linkedResource] });
    await verify(getLinkedResource, { ...taskInput, resourceId: linkedResource.id }, linkedResource);
    expect(requests).toEqual(new Map(Array.from(successful.keys(), path => [path, 2])));
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);
