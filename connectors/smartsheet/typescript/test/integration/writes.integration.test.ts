// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, jsonCodec, type Codec, type Flow } from '@superdurable/dex';
import { SecretString, StaticCredentialProvider } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, loadScenarios, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';
import * as smartsheet from '../../src/index.js';
import { parseProviderJSON } from '../../src/client.js';
import { ConnectionName } from '../../examples/smartsheet-lookup/flow.js';
import * as flows from '../../examples/smartsheet-lookup/write-flows.js';

it('runs Smartsheet writes and enforces the create send cap through Dex', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../conformance/connectors/smartsheet/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'smartsheet', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { apiKey: new SecretString('test-secret-key') }]]);
  const provider = new smartsheet.Client({ baseUrl: 'http://127.0.0.1:8848/2.0' }, credentials, {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const connection = smartsheet.newConnection(provider, ConnectionName);
  const addRow = new flows.AddRowFlow(connection);
  const updateRow = new flows.UpdateRowFlow(connection);
  const deleteRow = new flows.DeleteRowFlow(connection);
  const createSheetInWorkspace = new flows.CreateSheetInWorkspaceFlow(connection);
  const createSheetInFolder = new flows.CreateSheetInFolderFlow(connection);
  const updateSheet = new flows.UpdateSheetFlow(connection);
  const deleteSheet = new flows.DeleteSheetFlow(connection);
  const addColumn = new flows.AddColumnFlow(connection);
  const updateColumn = new flows.UpdateColumnFlow(connection);
  const deleteColumn = new flows.DeleteColumnFlow(connection);
  const createFolderInWorkspace = new flows.CreateFolderInWorkspaceFlow(connection);
  const createFolderInFolder = new flows.CreateFolderInFolderFlow(connection);
  const updateFolder = new flows.UpdateFolderFlow(connection);
  const deleteFolder = new flows.DeleteFolderFlow(connection);
  const createWorkspace = new flows.CreateWorkspaceFlow(connection);
  const updateWorkspace = new flows.UpdateWorkspaceFlow(connection);
  const deleteWorkspace = new flows.DeleteWorkspaceFlow(connection);
  const registry = new Registry([
    addRow,
    updateRow,
    deleteRow,
    createSheetInWorkspace,
    createSheetInFolder,
    updateSheet,
    deleteSheet,
    addColumn,
    updateColumn,
    deleteColumn,
    createFolderInWorkspace,
    createFolderInFolder,
    updateFolder,
    deleteFolder,
    createWorkspace,
    updateWorkspace,
    deleteWorkspace,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-smartsheet-writes-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(addRow, smartsheet.AddRowInputSchema.parse, byName.get('addRow-added')!);
    await verify(updateRow, smartsheet.UpdateRowInputSchema.parse, byName.get('updateRow-updated')!);
    await verify(deleteRow, smartsheet.DeleteRowInputSchema.parse, byName.get('deleteRow-deleted')!);
    await verify(createSheetInWorkspace, smartsheet.CreateSheetInWorkspaceInputSchema.parse, byName.get('createSheetInWorkspace-created')!);
    await verify(createSheetInFolder, smartsheet.CreateSheetInFolderInputSchema.parse, byName.get('createSheetInFolder-created')!);
    await verify(updateSheet, smartsheet.UpdateSheetInputSchema.parse, byName.get('updateSheet-updated')!);
    await verify(deleteSheet, smartsheet.DeleteSheetInputSchema.parse, byName.get('deleteSheet-deleted')!);
    await verify(addColumn, smartsheet.AddColumnInputSchema.parse, byName.get('addColumn-added')!);
    await verify(updateColumn, smartsheet.UpdateColumnInputSchema.parse, byName.get('updateColumn-updated')!);
    await verify(deleteColumn, smartsheet.DeleteColumnInputSchema.parse, byName.get('deleteColumn-deleted')!);
    await verify(createFolderInWorkspace, smartsheet.CreateFolderInWorkspaceInputSchema.parse, byName.get('createFolderInWorkspace-created')!);
    await verify(createFolderInFolder, smartsheet.CreateFolderInFolderInputSchema.parse, byName.get('createFolderInFolder-created')!);
    await verify(updateFolder, smartsheet.UpdateFolderInputSchema.parse, byName.get('updateFolder-updated')!);
    await verify(deleteFolder, smartsheet.DeleteFolderInputSchema.parse, byName.get('deleteFolder-deleted')!);
    await verify(createWorkspace, smartsheet.CreateWorkspaceInputSchema.parse, byName.get('createWorkspace-created')!);
    await verify(updateWorkspace, smartsheet.UpdateWorkspaceInputSchema.parse, byName.get('updateWorkspace-updated')!);
    await verify(deleteWorkspace, smartsheet.DeleteWorkspaceInputSchema.parse, byName.get('deleteWorkspace-deleted')!);

    await verify(deleteColumn, smartsheet.DeleteColumnInputSchema.parse, byName.get('deleteColumn-retry-confirmed-absent')!);
    await verify(createWorkspace, smartsheet.CreateWorkspaceInputSchema.parse, byName.get('createWorkspace-retry-503')!);

    const capped = byName.get('createWorkspace-send-cap')!;
    recorder = new ExchangeRecorder(capped, '');
    const flowID = `smartsheet-typescript-create-cap-${randomUUID()}`;
    await client.startFlow(createWorkspace, flowID, smartsheet.CreateWorkspaceInputSchema.parse(capped.input));
    const result = await client.waitForFlow(flowID, 30_000);
    recorder.finish();
    expect(result.status).toBe('failed');
    expect(result.errorMessage).toMatch(/uncertain/i);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '');
    const id = `smartsheet-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    const expected = scenario.recordedOutputJSON ?? JSON.stringify(scenario.expected.output);
    expect(result.singleOutput(providerJSONCodec)).toEqual(parseProviderJSON(expected));
  }

}, 120_000);

const providerJSONCodec: Codec<unknown> = {
  ...jsonCodec<unknown>(),
  decode(value) {
    if (value.kind !== 'json') throw new TypeError('Smartsheet Flow result must be JSON');
    return parseProviderJSON(value.data);
  },
};
