// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString, StaticCredentialProvider } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, loadScenarios, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';
import * as meistertask from '../../src/index.js';
import { ConnectionName } from '../../examples/task-inspection/flow.js';
import * as limitedFlows from '../../examples/task-inspection/limited-flows.js';
import * as flows from '../../examples/task-inspection/safe-flows.js';

it('runs MeisterTask writes through a real Dex Worker', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../conformance/connectors/meistertask/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'meistertask', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { apiToken: new SecretString('sample-meistertask-api-token') }]]);
  const provider = new meistertask.MeisterTaskClient({ baseUrl: 'http://127.0.0.1:8848/api' }, credentials, {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const connection = meistertask.newConnection(provider, reference);
  const updateChecklistItem = new flows.UpdateChecklistItemFlow(connection);
  const deleteChecklistItem = new flows.DeleteChecklistItemFlow(connection);
  const updateChecklist = new flows.UpdateChecklistFlow(connection);
  const deleteChecklist = new flows.DeleteChecklistFlow(connection);
  const removeTaskLabel = new flows.RemoveTaskLabelFlow(connection);
  const deleteComment = new flows.DeleteCommentFlow(connection);
  const updateSection = new flows.UpdateSectionFlow(connection);
  const updateProject = new flows.UpdateProjectFlow(connection);
  const updateTask = new flows.UpdateTaskFlow(connection);
  const createChecklistItem = new limitedFlows.CreateChecklistItemFlow(connection);
  const createTaskChecklist = new limitedFlows.CreateTaskChecklistFlow(connection);
  const addTaskLabel = new limitedFlows.AddTaskLabelFlow(connection);
  const createComment = new limitedFlows.CreateCommentFlow(connection);
  const createSection = new limitedFlows.CreateSectionFlow(connection);
  const createProject = new limitedFlows.CreateProjectFlow(connection);
  const createTask = new limitedFlows.CreateTaskFlow(connection);
  const registry = new Registry([
    updateChecklistItem,
    deleteChecklistItem,
    updateChecklist,
    deleteChecklist,
    removeTaskLabel,
    deleteComment,
    updateSection,
    updateProject,
    updateTask,
    createChecklistItem,
    createTaskChecklist,
    addTaskLabel,
    createComment,
    createSection,
    createProject,
    createTask,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-meistertask-reads-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(updateChecklistItem, meistertask.UpdateChecklistItemInputSchema.parse, byName.get('updateChecklistItem-success')!);
    await verify(deleteChecklistItem, meistertask.DeleteChecklistItemInputSchema.parse, byName.get('deleteChecklistItem-success')!);
    await verify(updateChecklist, meistertask.UpdateChecklistInputSchema.parse, byName.get('updateChecklist-success')!);
    await verify(deleteChecklist, meistertask.DeleteChecklistInputSchema.parse, byName.get('deleteChecklist-success')!);
    await verify(removeTaskLabel, meistertask.RemoveTaskLabelInputSchema.parse, byName.get('removeTaskLabel-success')!);
    await verify(deleteComment, meistertask.DeleteCommentInputSchema.parse, byName.get('deleteComment-success')!);
    await verify(updateSection, meistertask.UpdateSectionInputSchema.parse, byName.get('updateSection-success')!);
    await verify(updateProject, meistertask.UpdateProjectInputSchema.parse, byName.get('updateProject-success')!);
    await verify(updateTask, meistertask.UpdateTaskInputSchema.parse, byName.get('updateTask-updated')!);
    await verify(updateTask, meistertask.UpdateTaskInputSchema.parse, byName.get('updateTask-serverFailureThenSuccess')!);
    await verify(createChecklistItem, meistertask.CreateChecklistItemInputSchema.parse, byName.get('createChecklistItem-success')!);
    await verify(createTaskChecklist, meistertask.CreateTaskChecklistInputSchema.parse, byName.get('createTaskChecklist-success')!);
    await verify(addTaskLabel, meistertask.AddTaskLabelInputSchema.parse, byName.get('addTaskLabel-success')!);
    await verify(createComment, meistertask.CreateCommentInputSchema.parse, byName.get('createComment-success')!);
    await verify(createSection, meistertask.CreateSectionInputSchema.parse, byName.get('createSection-success')!);
    await verify(createProject, meistertask.CreateProjectInputSchema.parse, byName.get('createProject-success')!);
    await verify(createTask, meistertask.CreateTaskInputSchema.parse, byName.get('createTask-created')!);
    await verify(createTask, meistertask.CreateTaskInputSchema.parse, byName.get('createTask-unavailableThenSuccess')!);
    await verify(createTask, meistertask.CreateTaskInputSchema.parse, byName.get('createTask-uncertain')!);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '/api');
    const id = `meistertask-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    if (scenario.expected.uncertain) {
      expect(result.status).toBe('failed');
      expect(result.errorMessage).toContain('uncertain');
      return;
    }
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
  }

}, 120_000);
