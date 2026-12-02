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
import * as flows from '../../examples/task-inspection/operations.js';

it('runs MeisterTask reads through a real Dex Worker', async () => {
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
  const listChecklistItems = new flows.ListChecklistItemsFlow(connection);
  const getChecklistItem = new flows.GetChecklistItemFlow(connection);
  const listTaskChecklists = new flows.ListTaskChecklistsFlow(connection);
  const getChecklist = new flows.GetChecklistFlow(connection);
  const listProjectLabels = new flows.ListProjectLabelsFlow(connection);
  const listTaskLabels = new flows.ListTaskLabelsFlow(connection);
  const listComments = new flows.ListCommentsFlow(connection);
  const getComment = new flows.GetCommentFlow(connection);
  const listSections = new flows.ListSectionsFlow(connection);
  const getSection = new flows.GetSectionFlow(connection);
  const listProjects = new flows.ListProjectsFlow(connection);
  const getProject = new flows.GetProjectFlow(connection);
  const listTasks = new flows.ListTasksFlow(connection);
  const registry = new Registry([
    listChecklistItems,
    getChecklistItem,
    listTaskChecklists,
    getChecklist,
    listProjectLabels,
    listTaskLabels,
    listComments,
    getComment,
    listSections,
    getSection,
    listProjects,
    getProject,
    listTasks,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-meistertask-reads-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(listChecklistItems, meistertask.ListChecklistItemsInputSchema.parse, byName.get('listChecklistItems-success')!);
    await verify(getChecklistItem, meistertask.GetChecklistItemInputSchema.parse, byName.get('getChecklistItem-success')!);
    await verify(listTaskChecklists, meistertask.ListTaskChecklistsInputSchema.parse, byName.get('listTaskChecklists-success')!);
    await verify(getChecklist, meistertask.GetChecklistInputSchema.parse, byName.get('getChecklist-success')!);
    await verify(listProjectLabels, meistertask.ListProjectLabelsInputSchema.parse, byName.get('listProjectLabels-success')!);
    await verify(listTaskLabels, meistertask.ListTaskLabelsInputSchema.parse, byName.get('listTaskLabels-success')!);
    await verify(listComments, meistertask.ListCommentsInputSchema.parse, byName.get('listComments-success')!);
    await verify(getComment, meistertask.GetCommentInputSchema.parse, byName.get('getComment-success')!);
    await verify(listSections, meistertask.ListSectionsInputSchema.parse, byName.get('listSections-success')!);
    await verify(getSection, meistertask.GetSectionInputSchema.parse, byName.get('getSection-success')!);
    await verify(listProjects, meistertask.ListProjectsInputSchema.parse, byName.get('listProjects-success')!);
    await verify(getProject, meistertask.GetProjectInputSchema.parse, byName.get('getProject-success')!);
    await verify(listTasks, meistertask.ListTasksInputSchema.parse, byName.get('listTasks-listed')!);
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
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
  }

}, 120_000);
