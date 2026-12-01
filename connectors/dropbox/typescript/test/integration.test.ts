// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString, StaticCredentialProvider } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import {
  DropboxClient, newConnection, type DeletedPath, type EnsuredFolder, type EntryMetadata, type SearchFilesPage,
} from '../src/index.js';
import { CopyPathFlow, DeletePathFlow, EnsureFolderFlow, MovePathFlow, SearchFilesFlow } from '../examples/file-lookup/files.js';
import { ConnectionName } from '../examples/file-lookup/flow.js';
import { verifyDropboxMetadata } from '../examples/file-lookup/integration.js';

it('reads Dropbox metadata through real Dex', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  await verifyDropboxMetadata(address);
}, 75_000);

it('reads a destination before retrying a copy and exercises all file management Flows', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const folderPath = '/project';
  const sourcePath = '/project/source.txt';
  const copiedPath = '/project/copy.txt';
  const movedPath = '/project/moved.txt';
  const fileId = 'id:copied';
  const calls: string[] = [];
  const reference = { provider: 'dropbox', name: ConnectionName };
  const credential = {
    oauthClientId: 'inert-app', oauthClientSecret: new SecretString('inert-app-secret'),
    accessToken: new SecretString('inert-dropbox-access-token'), refreshToken: new SecretString('inert-refresh'),
  };
  const provider = new DropboxClient({ baseUrl: 'http://127.0.0.1:12345' },
    new StaticCredentialProvider([[reference, credential]]), {
      send: async request => {
        expect(request.method).toBe('POST');
        expect(request.headers?.Authorization).toBe('Bearer inert-dropbox-access-token');
        const url = new URL(request.url);
        expect(url.pathname).toMatch(/^\/2\/files\//);
        const operation = url.pathname.split('/').at(-1)!;
        calls.push(operation);
        const body = JSON.parse(Buffer.from(request.body ?? []).toString());
        const reply = (status: number, value?: object) => ({ status, headers: {}, body: Buffer.from(value ? JSON.stringify(value) : '') });
        switch (operation) {
          case 'search_v2':
            expect(body).toEqual({ query: 'source', options: { max_results: 2, path: folderPath } });
            return reply(200, { has_more: false, matches: [{ metadata: { metadata: {
              '.tag': 'file', id: 'id:source', name: 'source.txt', path_display: sourcePath,
            } } }] });
          case 'create_folder_v2':
            expect(body).toEqual({ path: folderPath, autorename: false });
            return reply(409, { error_summary: 'path/conflict/folder/' });
          case 'get_metadata':
            expect(body).toEqual({ path: copiedPath });
            return reply(409, { error_summary: 'path/not_found/' });
          case 'delete_v2':
            expect(body).toEqual({ path: movedPath });
            return reply(409, { error_summary: 'path_lookup/not_found/' });
          case 'copy_v2':
          case 'move_v2': {
            const isCopy = operation === 'copy_v2';
            const destination = isCopy ? copiedPath : movedPath;
            expect(body).toEqual({ from_path: isCopy ? sourcePath : copiedPath, to_path: destination, autorename: false });
            if (isCopy && calls.filter(call => call === 'copy_v2').length === 1) return reply(500);
            return reply(200, { metadata: {
              '.tag': 'file', id: fileId, name: destination.split('/').at(-1), path_display: destination,
            } });
          }
          default: throw new Error(`unexpected operation ${operation}`);
        }
      },
    });
  const connection = newConnection(provider, reference);
  const search = new SearchFilesFlow(connection);
  const ensure = new EnsureFolderFlow(connection);
  const copy = new CopyPathFlow(connection);
  const move = new MovePathFlow(connection);
  const remove = new DeletePathFlow(connection);
  const registry = new Registry([search, ensure, copy, move, remove]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-dropbox-files-'));
  const cache = openBlobCache({ directory, maxBytes: 1 << 24 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const found = await run(search, { query: 'source', path: folderPath, maxResults: 2 });
    const folder = await run(ensure, { path: folderPath });
    const copied = await run(copy, { fromPath: sourcePath, toPath: copiedPath });
    const moved = await run(move, { fromPath: copiedPath, toPath: movedPath });
    const removed = await run(remove, { path: movedPath });
    expect(found.singleOutput<SearchFilesPage>().entries?.[0]?.pathDisplay).toBe(sourcePath);
    expect(folder.singleOutput<EnsuredFolder>().path).toBe(folderPath);
    expect(copied.singleOutput<EntryMetadata>()).toMatchObject({ id: fileId, pathDisplay: copiedPath });
    expect(moved.singleOutput<EntryMetadata>()).toMatchObject({ id: fileId, pathDisplay: movedPath });
    expect(removed.singleOutput<DeletedPath>().path).toBe(movedPath);
    expect(calls).toEqual(['search_v2', 'create_folder_v2', 'copy_v2', 'get_metadata', 'copy_v2', 'move_v2', 'delete_v2']);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function run<Input>(flow: Flow<Input>, input: Input) {
    const flowId = `dropbox-files-ts-${randomUUID()}`;
    await client.startFlow(flow, flowId, input);
    const result = await client.waitForFlow(flowId, 45_000);
    expect(result.status, result.errorMessage).toBe('completed');
    return result;
  }
}, 120_000);
