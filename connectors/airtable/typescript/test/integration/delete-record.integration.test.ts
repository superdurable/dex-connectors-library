// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { AirtableClient } from '../../src/client.js';
import { newConnection, type DeletedRecord } from '../../src/index.js';
import { ConnectionName, DeleteRecordFlow } from '../../examples/delete-record/flow.js';

it('retries a deletion through real Dex and returns the confirmed record ID', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const requests: string[] = [];
  const server = createServer((request, response) => {
    requests.push(`${request.method} ${request.url}`);
    if (request.headers.authorization !== 'Bearer patTESTtoken.0123456789abcdef') { response.writeHead(401).end(); return; }
    if (requests.length === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' });
    response.end(JSON.stringify({ id: 'recPolicyStandard', deleted: true }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Airtable fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-airtable-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new AirtableClient({ endpoint: `http://127.0.0.1:${address.port}` }, {
    resolve: async () => ({ personalAccessToken: new SecretString('patTESTtoken.0123456789abcdef') }),
  });
  const flow = new DeleteRecordFlow(newConnection(provider, { provider: 'airtable', name: ConnectionName }));
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const input = { baseId: 'appRefundBase0001', tableIdOrName: 'tblPolicies000001', recordId: 'recPolicyStandard' };
    const successId = `airtable-delete-${randomUUID()}`;
    await client.startFlow(flow, successId, input);
    const success = await client.waitForFlow(successId, 60_000);
    expect(success.status, success.errorMessage).toBe('completed');
    expect(success.singleOutput<DeletedRecord>()).toEqual({ recordId: 'recPolicyStandard' });
    expect(requests).toEqual(Array(2).fill('DELETE /v0/appRefundBase0001/tblPolicies000001/recPolicyStandard'));
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 90_000);
