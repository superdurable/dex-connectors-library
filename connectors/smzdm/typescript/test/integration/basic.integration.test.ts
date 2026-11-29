// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { SMZDMClient } from '../../src/client.js';
import { newConnection, SearchProductsInputSchema, type Credentials } from '../../src/index.js';
import { ConnectionName, SMZDMInspectionFlow } from '../../examples/basic/flow.js';

it('retries provider 503 and persists the result through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const scenarios = JSON.parse(await readFile(new URL('../../../../../conformance/connectors/smzdm/scenarios.json', import.meta.url), 'utf8')) as { scenarios: Array<{ name: string; input: object; exchanges: Array<{ status?: number; headers?: Record<string, string>; body?: string }>; expected: { output: unknown } }> };
  const fixture = scenarios.scenarios.find(scenario => scenario.name === 'searchProducts-found');
  if (!fixture) throw new Error('missing Go-recorded happy-path fixture');
  const echoed = scenarios.scenarios.find(scenario => scenario.name === 'searchProducts-escapedSigningSecret');
  if (!echoed) throw new Error('Missing credential echo fixture');
  let attempts = 0;
  const server = createServer((request, response) => {
    const incoming = new URL(request.url ?? '', 'http://127.0.0.1');
    if (request.method !== 'GET' || incoming.pathname !== '/gateway/v1/searchapi/search/list'
      || incoming.searchParams.get('sign') !== "D504C1B72188E346CE127B775D8D624E") {
      response.writeHead(400).end(); return;
    }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    const exchange = (attempts === 2 ? fixture : echoed).exchanges.at(-1)!;
    response.writeHead(exchange.status ?? 200, exchange.headers ?? {}).end(exchange.body ?? '');
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('SMZDM fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-smzdm-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { appKey: new SecretString('123456789'), appSecret: new SecretString('88888888') };
  const provider = new SMZDMClient({baseUrl: `http://127.0.0.1:${address.port}/gateway`, timeoutMs: 0, maxResponseBytes: 0, requestFrom: ''}, {resolve: async () => credentials}, {now: () => new Date(1731510000000)});
  const connection = newConnection(provider, { provider: 'smzdm', name: ConnectionName });
  const flow = new SMZDMInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `smzdm-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, SearchProductsInputSchema.parse(fixture.input));
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(fixture.expected.output);
    expect(attempts).toBe(2);
    const rejectedId = `smzdm-echo-${randomUUID()}`;
    await client.startFlow(flow, rejectedId, SearchProductsInputSchema.parse(echoed.input));
    const rejected = await client.waitForFlow(rejectedId, 60_000);
    expect(rejected.status).toBe('failed');
    expect(rejected.errorMessage).not.toContain("88888888");
    expect(attempts).toBe(3);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
