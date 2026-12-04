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
import { QingcloudClient } from '../../src/client.js';
import { exactIntegerJSONCodec, parseExactIntegerJSON, newConnection, type Credentials } from '../../src/index.js';
import { ConnectionName, QingcloudInspectionFlow } from '../../examples/basic/flow.js';

it('retries a provider 503 and persists the result through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const paths: string[] = [];
  const server = createServer((request, response) => {
    paths.push(request.url ?? "");
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end("{\"action\":\"DescribeZonesResponse\",\"ret_code\":0,\"total_count\":9223372036854775807,\"zone_set\":[{\"zone_id\":\"pek3a\",\"status\":\"active\"}]}");
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Qingcloud fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-qingcloud-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { accessKeyId: 'REDACTED_QINGCLOUD_ACCESS_KEY', secretAccessKey: new SecretString('REDACTED_QINGCLOUD_SECRET') };
  const provider = new QingcloudClient({baseUrl:`http://127.0.0.1:${address.port}`}, {resolve: async () => credentials});
  const connection = newConnection(provider, { provider: 'qingcloud', name: ConnectionName });
  const flow = new QingcloudInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `qingcloud-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, {});
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput(exactIntegerJSONCodec())).toEqual({ zones: [{ zoneId: 'pek3a', status: 'active' }], totalCount: parseExactIntegerJSON('9223372036854775807') });
    expect(attempts).toBe(2);
    for (const path of paths) {
      const target = new URL(path, 'http://localhost');
      expect(target.pathname).toBe('/iaas/');
      expect(target.searchParams.get('action')).toBe('DescribeZones');
      expect(target.searchParams.get('signature')).toBeTruthy();
    }
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
