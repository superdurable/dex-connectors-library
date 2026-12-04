// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer, type Server } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { ContentfulClient, newConnection, exactIntegerJSONCodec, parseExactIntegerJSON, type ContentfulReadOutput } from '../../src/index.js';
import { InspectDeliveryFlow, type DeliverySelection } from '../../examples/sample-contentful/delivery.js';
import { ConnectionName } from '../../examples/sample-contentful/flow.js';

it('inspects six delivery resources and retries a transient failure', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const paths: string[] = [];
  const responses = new Map<string, string>([
    ['/spaces/space123', '{"sys":{"id":"space123"}}'],
    ['/spaces/space123/environments/master/assets?limit=2&skip=9007199254740993', '{"items":[]}'],
    ['/spaces/space123/environments/master/assets/item', '{"sys":{"id":"item"},"width":9007199254740993}'],
    ['/spaces/space123/environments/master/content_types?limit=2', '{"items":[{"sys":{"id":"item"}}]}'],
    ['/spaces/space123/environments/master/content_types/item', '{"sys":{"id":"item"},"fields":[]}'],
    ['/spaces/space123/environments/master/locales', '{"items":[{"code":"fr-CA"}]}'],
  ]);
  const server = createServer((request, response) => {
    const path = request.url ?? '';
    paths.push(path);
    if (request.headers.authorization !== 'Bearer test-token') { response.writeHead(401).end(); return; }
    if (request.method !== 'GET' || !responses.has(path)) { response.writeHead(404).end(); return; }
    if (paths.length === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(responses.get(path));
  });
  const port = await bindFixturePort(server);
  const directory = await mkdtemp(join(tmpdir(), 'dex-contentful-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new ContentfulClient({ baseUrl: `http://127.0.0.1:${port}` }, {
    resolve: async () => ({ deliveryToken: new SecretString('test-token') }),
  });
  const flow = new InspectDeliveryFlow(newConnection(provider, { provider: 'contentful', name: ConnectionName }));
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const selections: [DeliverySelection, string][] = [
      [{ resource: 'space', spaceId: 'space123', environmentId: 'master', resourceId: 'item' }, '/spaces/space123'],
      [{ resource: 'assets', spaceId: 'space123', environmentId: 'master', resourceId: 'item', limit: 2, skip: (parseExactIntegerJSON('9007199254740993') as DeliverySelection['skip']) }, '/spaces/space123/environments/master/assets?limit=2&skip=9007199254740993'],
      [{ resource: 'asset', spaceId: 'space123', environmentId: 'master', resourceId: 'item' }, '/spaces/space123/environments/master/assets/item'],
      [{ resource: 'contentTypes', spaceId: 'space123', environmentId: 'master', resourceId: 'item', limit: 2 }, '/spaces/space123/environments/master/content_types?limit=2'],
      [{ resource: 'contentType', spaceId: 'space123', environmentId: 'master', resourceId: 'item' }, '/spaces/space123/environments/master/content_types/item'],
      [{ resource: 'locales', spaceId: 'space123', environmentId: 'master', resourceId: 'item' }, '/spaces/space123/environments/master/locales'],
    ];
    for (const [input, path] of selections) {
      const flowId = 'contentful-schema-' + randomUUID();
      await client.startFlow(flow, flowId, input);
      const result = await client.waitForFlow(flowId, 45_000);
      expect(result.status, result.errorMessage).toBe('completed');
      expect(JSON.stringify(result.singleOutput(exactIntegerJSONCodec<ContentfulReadOutput>()).data)).toBe(responses.get(path));
    }
    expect(paths).toEqual(['/spaces/space123', ...responses.keys()]);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 90_000);

async function bindFixturePort(server: Server): Promise<number> {
  await new Promise<void>((resolve, reject) => {
    server.once('error', reject);
    server.listen(0, '127.0.0.1', () => {
      server.off('error', reject);
      resolve();
    });
  });
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Contentful fixture has no TCP port');
  return address.port;
}
