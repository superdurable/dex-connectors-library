// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString, StaticCredentialProvider } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { OneDriveClient } from '../src/client.js';
import { newConnection, type CopyFileOutput, type DeleteItemOutput, type DriveItem, type MoveItemOutput, type RenameItemOutput } from '../src/index.js';
import { CopyFileFlow, DeleteItemFlow, MoveItemFlow, RenameItemFlow } from '../examples/get-file/items.js';
import { ConnectionName, GetFileFlow } from '../examples/get-file/flow/workflow.js';

it('reads file metadata through real Dex and fails an unwired provider rejection', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const requests: string[] = [];
  const server = createServer((request, response) => {
    requests.push(`${request.method} ${request.url}`);
    if (request.headers.authorization !== 'Bearer graph-integration-token') { response.writeHead(401).end(); return; }
    if (request.method !== 'GET') { response.writeHead(405).end(); return; }
    if (request.url?.includes('/items/rejected')) { response.writeHead(403, { 'Content-Type': 'application/json' }).end('{}'); return; }
    if (!request.url?.includes('/items/accepted')) { response.writeHead(404).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' });
    response.end(JSON.stringify({ id: 'accepted', name: 'report.txt', size: 12, file: { mimeType: 'text/plain' }, parentReference: { driveId: 'teamDriveKey-2', id: 'root' } }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Graph fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-onedrive-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new OneDriveClient({ endpoint: `http://127.0.0.1:${address.port}` },
    new StaticCredentialProvider([[{ provider: 'microsoft', name: ConnectionName }, { accessToken: new SecretString('graph-integration-token') }]]));
  const flow = new GetFileFlow(newConnection(provider, { provider: 'microsoft', name: ConnectionName }));
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const successID = `onedrive-read-${randomUUID()}`;
    await client.startFlow(flow, successID, { driveId: 'teamDriveKey-2', itemId: 'accepted' });
    const success = await client.waitForFlow(successID, 60_000);
    expect(success.status, success.errorMessage).toBe('completed');
    expect(success.singleOutput<DriveItem>().id).toBe('accepted');
    const rejectionID = `onedrive-rejected-${randomUUID()}`;
    await client.startFlow(flow, rejectionID, { driveId: 'teamDriveKey-2', itemId: 'rejected' });
    const rejected = await client.waitForFlow(rejectionID, 60_000);
    expect(rejected.status).toBe('failed');
    expect(rejected.errorMessage).toContain('providerRejected');
    expect(requests).toHaveLength(2);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 90_000);

it('queues a copy after retry and runs item updates through real Dex', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const driveId = 'synthetic-drive';
  const destinationFolderId = 'folder-1';
  const name = 'Copy.txt';
  const itemId = 'destination-1';
  const parentFolderId = 'archive-folder';
  const renamed = 'Renamed.txt';
  const calls: string[] = [];
  const reference = { provider: 'microsoft', name: ConnectionName };
  const provider = new OneDriveClient(
    { endpoint: 'http://127.0.0.1:12345' },
    new StaticCredentialProvider([[reference, { accessToken: new SecretString('inert-graph-token') }]]),
    { transport: {
      async send(request) {
        const target = new URL(request.url);
        const itemPath = `/v1.0/drives/${driveId}/items/`;
        const reply = (status: number, value?: object) => ({ status, headers: {}, body: Buffer.from(value ? JSON.stringify(value) : '') });
        expect(request.headers?.Authorization).toBe('Bearer inert-graph-token');
        if (request.method === 'GET') {
          expect(target.pathname).toBe(`${itemPath}${destinationFolderId}:/${name}`);
          calls.push('read');
          return reply(404);
        }
        if (request.method === 'POST') {
          expect(target.pathname).toBe(`${itemPath}source-1/copy`);
          expect(JSON.parse(Buffer.from(request.body ?? []).toString())).toEqual({
            name, parentReference: { driveId, id: destinationFolderId },
          });
          calls.push('copy');
          return reply(calls.filter(call => call === 'copy').length === 1 ? 503 : 202);
        }
        expect(target.pathname).toBe(itemPath + itemId);
        if (request.method === 'DELETE') {
          calls.push('delete');
          return reply(404);
        }
        expect(request.method).toBe('PATCH');
        const body = JSON.parse(Buffer.from(request.body ?? []).toString());
        const isMove = 'parentReference' in body;
        expect(body).toEqual(isMove ? { parentReference: { id: parentFolderId } } : { name: renamed });
        calls.push(isMove ? 'move' : 'rename');
        return reply(200, { id: itemId, name: renamed, size: 6,
          parentReference: { driveId, id: isMove ? parentFolderId : destinationFolderId }, file: { mimeType: 'text/plain' } });
      },
    } },
  );
  const connection = newConnection(provider, reference);
  const copy = new CopyFileFlow(connection);
  const rename = new RenameItemFlow(connection);
  const move = new MoveItemFlow(connection);
  const remove = new DeleteItemFlow(connection);
  const registry = new Registry([copy, rename, move, remove]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-onedrive-items-'));
  const cache = openBlobCache({ directory, maxBytes: 1 << 24 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const queued = await run(copy, { driveId, itemId: 'source-1', destinationDriveId: driveId, destinationFolderId, name });
    const labeled = await run(rename, { driveId, itemId, name: renamed });
    const moved = await run(move, { driveId, itemId, parentFolderId });
    const removed = await run(remove, { driveId, itemId });
    expect(queued.singleOutput<CopyFileOutput>()).toEqual({ destinationDriveId: driveId, destinationFolderId, name, isQueued: true });
    expect(labeled.singleOutput<RenameItemOutput>().item.name).toBe(renamed);
    expect(moved.singleOutput<MoveItemOutput>().item.parentFolderId).toBe(parentFolderId);
    expect(removed.singleOutput<DeleteItemOutput>().itemId).toBe(itemId);
    expect(calls).toEqual(['read', 'copy', 'read', 'copy', 'rename', 'move', 'delete']);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function run<Input>(flow: Flow<Input>, input: Input) {
    const flowId = `onedrive-items-ts-${randomUUID()}`;
    await client.startFlow(flow, flowId, input);
    const result = await client.waitForFlow(flowId, 45_000);
    expect(result.status, result.errorMessage).toBe('completed');
    return result;
  }
}, 120_000);
