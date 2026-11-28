// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { expect, it } from 'vitest';
import { newProjectConnection, type ProfilesPage } from '../../src/index.js';
import { ConnectionName, ProfileDirectoryFlow, profilesPageAttribute } from '../../examples/profile-directory/flow.js';

it('retries a provider 503 and persists a page through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const personId = '3003';
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Klaviyo-API-Key pk_test_key') { response.writeHead(401).end(); return; }
    const url = new URL(request.url ?? '/', 'http://localhost');
    if (url.pathname !== '/api/profiles' || url.searchParams.get('fields[profile]') !== 'email' ||
        url.searchParams.get('page[size]') !== '10' || url.searchParams.get('filter') !== 'equals(email,"reader@example.invalid")') {
      response.writeHead(400).end(); return;
    }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    if (attempts === 3 && url.searchParams.get('page[cursor]') === 'second+/=') {
      response.writeHead(200).end(JSON.stringify({ data: [], links: { next: null } })); return;
    }
    response.writeHead(200).end(JSON.stringify({
      data: [{ type: 'profile', id: personId, attributes: { email: 'reader@example.invalid', phone: 'unprojected' } }],
      links: { next: 'https://other.invalid/profiles?page%5Bcursor%5D=second%2B%2F%3D' },
    }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Klaviyo fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-klaviyo-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const configFile = join(directory, 'connections.json');
  await writeFile(configFile, JSON.stringify({
    schemaVersion: 'connectors.dex.dev/local-connections/v1alpha1',
    connections: [{
      connectorId: 'klaviyo', connectionName: ConnectionName, provider: 'klaviyo',
      modulePath: 'github.com/superdurable/dex-connectors-library/connectors/klaviyo/go',
      configuration: { baseUrl: `http://127.0.0.1:${address.port}/api` },
      credentials: { private_api_key: 'pk_test_key' },
    }],
  }), { mode: 0o600 });
  const connection = newProjectConnection(await loadFromEnvironment({ DEX_CONNECTOR_CONFIG_FILE: configFile }), ConnectionName);
  const flow = new ProfileDirectoryFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `klaviyo-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { pageSize: 10, email: 'reader@example.invalid' });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    const page = result.singleOutput<ProfilesPage>();
    expect(page).toEqual({ profiles: [{ id: personId, email: 'reader@example.invalid' }], nextCursor: 'second+/=' });
    expect(await client.getAttributes(flowId, profilesPageAttribute)).toEqual([page]);
    const nextId = `klaviyo-typescript-${randomUUID()}`;
    await client.startFlow(flow, nextId, { pageSize: 10, cursor: page.nextCursor, email: 'reader@example.invalid' });
    const next = await client.waitForFlow(nextId, 60_000);
    expect(next.status, next.errorMessage).toBe('completed');
    expect(next.singleOutput<ProfilesPage>()).toEqual({ profiles: [], nextCursor: '' });
    expect(attempts).toBe(3);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
