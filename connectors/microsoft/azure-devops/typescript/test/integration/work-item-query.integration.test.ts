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
import { AzureDevOpsClient } from '@superdurable/connector-microsoft-azure-devops';
import { newConnection, type WorkItemIDs } from '@superdurable/connector-microsoft-azure-devops';
import { ConnectionName, WorkItemQueryFlow } from '../../examples/work-item-query/flow.js';

it('retries a provider 503 and persists work item IDs through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer(async (request, response) => {
    if (request.headers.authorization !== 'Basic OnN5bnRoZXRpYy1hcGkta2V5') { response.writeHead(401).end(); return; }
    if (request.url !== '/example/Team%20A/_apis/wit/wiql?%24top=20&api-version=7.1') { response.writeHead(404).end(); return; }
    let body = '';
    for await (const chunk of request) body += chunk.toString();
    if (request.method !== 'POST' || JSON.parse(body).query !== 'SELECT [System.Id] FROM WorkItems') {
      response.writeHead(400).end(); return;
    }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({ queryType: 'flat', workItems: [{ id: 144 }, { id: 7 }] }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('AzureDevOps fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-azure-devops-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new AzureDevOpsClient({ baseUrl: `http://127.0.0.1:${address.port}/example` }, {
    resolve: async () => ({ personalAccessToken: new SecretString('synthetic-api-key') }),
  });
  const connection = newConnection(provider, { provider: 'azure-devops', name: ConnectionName });
  const flow = new WorkItemQueryFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `azure-devops-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { project: 'Team A', wiql: 'SELECT [System.Id] FROM WorkItems', top: 20 });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<WorkItemIDs>().ids).toEqual([144, 7]);
    expect(attempts).toBe(2);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
