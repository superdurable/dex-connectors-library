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
import { answerRecordedRequest, ExchangeRecorder, loadScenarios, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import * as box from '../src/index.js';
import { ConnectionName } from '../examples/file-download/flow.js';
import * as flows from '../examples/file-download/operations.js';

it('runs Box operations through Dex and limits creation dispatches', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../conformance/connectors/box/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'box', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, {
    oauthClientId: 'client-id', oauthClientSecret: new SecretString('client-secret'),
    accessToken: new SecretString('test-token'), refreshToken: new SecretString('refresh-token'),
  }]]);
  const provider = new box.BoxClient({ baseUrl: 'http://127.0.0.1:12345', uploadBaseUrl: 'http://127.0.0.1:12345' },
    credentials, { send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)) });
  const connection = box.newConnection(provider, reference);
  const createFolder = new flows.CreateFolderFlow(connection);
  const copyFile = new flows.CopyFileFlow(connection);
  const copyFolder = new flows.CopyFolderFlow(connection);
  const updateFile = new flows.UpdateFileFlow(connection);
  const updateFolder = new flows.UpdateFolderFlow(connection);
  const shareFile = new flows.ShareFileFlow(connection);
  const shareFolder = new flows.ShareFolderFlow(connection);
  const createFile = new flows.CreateFileFlow(connection);
  const getFile = new flows.GetFileFlow(connection);
  const getFolder = new flows.GetFolderFlow(connection);
  const listFolderItems = new flows.ListFolderItemsFlow(connection);
  const searchFiles = new flows.SearchFilesFlow(connection);
  const searchFolders = new flows.SearchFoldersFlow(connection);
  const deleteFile = new flows.DeleteFileFlow(connection);
  const deleteFolder = new flows.DeleteFolderFlow(connection);
  const registry = new Registry([
    createFolder,
    copyFile,
    copyFolder,
    updateFile,
    updateFolder,
    shareFile,
    shareFolder,
    createFile,
    getFile,
    getFolder,
    listFolderItems,
    searchFiles,
    searchFolders,
    deleteFile,
    deleteFolder,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-box-management-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(client, createFolder, box.CreateBoxFolderInputSchema.parse, byName.get('createFolder-success')!);
    await verify(client, copyFile, box.CopyBoxFileInputSchema.parse, byName.get('copyFile-success')!);
    await verify(client, copyFolder, box.CopyBoxFolderInputSchema.parse, byName.get('copyFolder-success')!);
    await verify(client, updateFile, box.UpdateBoxFileInputSchema.parse, byName.get('updateFile-success')!);
    await verify(client, updateFolder, box.UpdateBoxFolderInputSchema.parse, byName.get('updateFolder-success')!);
    await verify(client, shareFile, box.ShareBoxFileInputSchema.parse, byName.get('shareFile-success')!);
    await verify(client, shareFolder, box.ShareBoxFolderInputSchema.parse, byName.get('shareFolder-success')!);
    await verify(client, createFile, box.CreateBoxFileInputSchema.parse, byName.get('createFile-success')!);
    await verify(client, getFile, box.GetFileInputSchema.parse, byName.get('getFile-success')!);
    await verify(client, getFolder, box.GetFolderInputSchema.parse, byName.get('getFolder-success')!);
    await verify(client, listFolderItems, box.ListFolderItemsInputSchema.parse, byName.get('listFolderItems-success')!);
    await verify(client, searchFiles, box.SearchFilesInputSchema.parse, byName.get('searchFiles-success')!);
    await verify(client, searchFolders, box.SearchFoldersInputSchema.parse, byName.get('searchFolders-success')!);
    await verify(client, deleteFile, box.DeleteFileInputSchema.parse, byName.get('deleteFile-success')!);
    await verify(client, deleteFolder, box.DeleteFolderInputSchema.parse, byName.get('deleteFolder-success')!);

    const metadata = byName.get('getFile-success')!;
    const large = '9223372036854775807';
    await verify(client, getFile, box.GetFileInputSchema.parse, {
      ...metadata, name: 'getFile-exact-int64',
      expected: { ...metadata.expected, output: box.parseExactIntegerJSON(JSON.stringify(metadata.expected.output)
        .replace('"size":5', `"size":${large}`)) },
      exchanges: metadata.exchanges.map(exchange => ({
        ...exchange, body: exchange.body!.replace('"size":5', `"size":${large}`),
      })),
    });

    const fileUnknown = byName.get('createFile-uncertain')!;
    const fileAccepted = byName.get('createFile-success')!.exchanges[0]!.body!;
    await verifyUncertain(client, createFile, box.CreateBoxFileInputSchema.parse, {
      ...fileUnknown,
      exchanges: fileUnknown.exchanges.map((exchange, index) =>
        index === fileUnknown.exchanges.length - 1 ? { ...exchange, body: fileAccepted } : exchange),
    });
    await verifyUncertain(client, copyFolder, box.CopyBoxFolderInputSchema.parse, byName.get('copyFolder-uncertain')!);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario);
    const id = `box-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput(box.exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
  }

  async function verifyUncertain<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input,
    scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario);
    const id = `box-uncertain-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status).toBe('failed');
    expect(result.errorMessage).toMatch(/uncertain/i);
  }
}, 120_000);
