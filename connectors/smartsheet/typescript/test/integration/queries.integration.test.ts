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
import * as flows from '../../examples/smartsheet-lookup/operations.js';

it('runs Smartsheet reads through a real Dex Worker', async () => {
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
  const getRow = new flows.GetRowFlow(connection);
  const listColumns = new flows.ListColumnsFlow(connection);
  const getColumn = new flows.GetColumnFlow(connection);
  const getFolder = new flows.GetFolderFlow(connection);
  const listWorkspaces = new flows.ListWorkspacesFlow(connection);
  const getWorkspace = new flows.GetWorkspaceFlow(connection);
  const registry = new Registry([
    getRow,
    listColumns,
    getColumn,
    getFolder,
    listWorkspaces,
    getWorkspace,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-smartsheet-reads-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(getRow, smartsheet.GetRowInputSchema.parse, byName.get('getRow-found')!);
    await verify(listColumns, smartsheet.ListColumnsInputSchema.parse, byName.get('listColumns-listed')!);
    await verify(getColumn, smartsheet.GetColumnInputSchema.parse, byName.get('getColumn-found')!);
    await verify(getFolder, smartsheet.GetFolderInputSchema.parse, byName.get('getFolder-found')!);
    await verify(listWorkspaces, smartsheet.ListWorkspacesInputSchema.parse, byName.get('listWorkspaces-listed')!);
    await verify(getWorkspace, smartsheet.GetWorkspaceInputSchema.parse, byName.get('getWorkspace-found')!);

    await verify(getRow, smartsheet.GetRowInputSchema.parse, byName.get('getRow-exact-cell-value')!);
    await verify(listWorkspaces, smartsheet.ListWorkspacesInputSchema.parse, byName.get('listWorkspaces-escaped-continuation')!);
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
