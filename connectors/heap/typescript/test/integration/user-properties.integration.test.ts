// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, type Flow, openBlobCache } from '@superdurable/dex';
import { expect, it } from 'vitest';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { AccountPropertiesFlow } from '../../examples/user-properties/account-properties.js';
import { EventFlow } from '../../examples/user-properties/event.js';
import { newProjectConnection } from '../../src/index.js';
import { ConnectionName, UserPropertiesFlow } from '../../examples/user-properties/flow.js';

it('retries a provider 503 and persists acceptance through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const writes: Array<{ path: string; body: Record<string, unknown> }> = [];
  const server = createServer((request, response) => {
    const path = request.url ?? '';
    if (request.method !== 'POST') {
      response.writeHead(405).end();
      return;
    }
    const chunks: Uint8Array[] = [];
    request.on('data', (chunk) => chunks.push(chunk));
    request.on('end', () => {
      writes.push({ path, body: JSON.parse(Buffer.concat(chunks).toString('utf8')) });
      const attempts = writes.filter((write) => write.path === path).length;
      response.writeHead(attempts % 2 ? 503 : 200).end();
    });
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Heap fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-heap-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const path = join(directory, 'connections.json');
  await writeFile(
    path,
    JSON.stringify({
      schemaVersion: 'connectors.dex.dev/local-connections/v1alpha1',
      connections: [
        {
          connectorId: 'heap',
          connectionName: ConnectionName,
          provider: 'heap',
          credentials: {},
          modulePath: 'github.com/superdurable/dex-connectors-library/connectors/heap/go',
          configuration: { appId: '12345', baseUrl: `http://127.0.0.1:${address.port}` },
        },
      ],
    }),
    { mode: 0o600 },
  );
  const project = await loadFromEnvironment({ DEX_CONNECTOR_CONFIG_FILE: path });
  const connection = newProjectConnection(project, ConnectionName);
  const user = new UserPropertiesFlow(connection);
  const account = new AccountPropertiesFlow(connection);
  const event = new EventFlow(connection);
  const registry = new Registry([user, account, event]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    async function runFlow<Input>(flow: Flow<Input>, input: Input): Promise<void> {
      const flowId = `heap-typescript-${randomUUID()}`;
      await client.startFlow(flow, flowId, input);
      const result = await client.waitForFlow(flowId, 60_000);
      expect(result.status, result.errorMessage).toBe('completed');
      expect(result.singleOutput()).toEqual({ accepted: true });
    }
    await runFlow(user, { identity: 'member-1', properties: { Plan: 'Pro' } });
    await runFlow(account, { accountId: 'account-1', properties: { Plan: 'Pro' } });
    for (let i = 0; i < 2; i++) await runFlow(event, { identity: 'member-1', event: 'Upgraded' });
    expect(writes.map((write) => write.path)).toEqual([
      '/api/add_user_properties',
      '/api/add_user_properties',
      '/api/add_account_properties',
      '/api/add_account_properties',
      '/api/track',
      '/api/track',
      '/api/track',
      '/api/track',
    ]);
    for (let i = 0; i < writes.length; i += 2) expect(writes[i]).toEqual(writes[i + 1]);
    expect(writes[0]?.body).toEqual({ app_id: '12345', identity: 'member-1', properties: { Plan: 'Pro' } });
    expect(writes[2]?.body).toEqual({
      app_id: '12345',
      account_id: 'account-1',
      properties: { Plan: 'Pro' },
    });
    for (const record of [writes[4], writes[6]])
      expect(record?.body).toEqual({
        app_id: '12345',
        identity: 'member-1',
        event: 'Upgraded',
        idempotency_key: expect.stringMatching(/^[a-f0-9]{64}$/),
      });
    expect(writes[4]?.body.idempotency_key).not.toBe(writes[6]?.body.idempotency_key);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}, 120_000);
