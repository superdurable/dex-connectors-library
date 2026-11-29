// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import assert from 'node:assert/strict';
import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client as DexClient, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { SecretString, StaticCredentialProvider } from '@superdurable/connectors-sdk';
import {
  Client,
  newConnection,
  type SignedInteger,
  parseExactIntegerJSON,
  exactIntegerJSONCodec,
} from '@superdurable/connector-harvest';
import { HarvestAccountDeletionFlow } from '../account-deletions/flow.js';
import { HarvestAccountReadFlow, type AccountRead } from './flow.js';

interface ReadScenario {
  name: string;
  operation: string;
  input: Omit<AccountRead, 'operation' | 'id' | 'clientId' | 'projectId'> & {
    id?: SignedInteger;
    clientId?: SignedInteger;
    projectId?: SignedInteger;
  };
  expected: { output: unknown };
  exchanges: {
    path: string;
    method: string;
    body: string;
    query?: Record<string, string[]>;
    requestHeaders: Record<string, string[]>;
  }[];
}

/** Verify each public query and its retry in a local Dex Flow. */
export async function verifyAccountReads(address: string, isDeletion = false): Promise<void> {
  const fixture =
    process.env.CONNECTOR_CONFORMANCE_FIXTURE ??
    new URL('../../../../../conformance/connectors/harvest/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(await readFile(fixture, 'utf8')) as {
    scenarios: ReadScenario[];
  };
  const cases = scenarios.filter(
    (s) =>
      (isDeletion || s.operation === 'getClient'
        ? s.name.endsWith('-wide-id')
        : s.name.endsWith('-success')) && s.exchanges[0]?.method === (isDeletion ? 'DELETE' : 'GET'),
  );
  assert.equal(new Set(cases.map((scenario) => scenario.operation)).size, isDeletion ? 10 : 20);
  const exchanges = new Map(cases.map((s) => [s.exchanges[0]!.path, s.exchanges[0]!]));
  const counts = new Map<string, number>();
  const server = createServer((request, response) => {
    const url = new URL(request.url ?? '/', 'http://localhost');
    const path = url.pathname.replace(/^\/v2/, '');
    const exchange = exchanges.get(path);
    const query = Object.fromEntries(
      [...new Set(url.searchParams.keys())].map((name) => [name, url.searchParams.getAll(name)]),
    );
    try {
      assert.ok(exchange);
      assert.equal(request.method, exchange.method);
      assert.deepEqual(query, exchange.query ?? {});
      for (const [name, values] of Object.entries(exchange.requestHeaders))
        assert.equal(request.headers[name.toLowerCase()], values[0]);
    } catch {
      response.writeHead(400).end();
      return;
    }
    const count = (counts.get(path) ?? 0) + 1;
    counts.set(path, count);
    if (isDeletion) response.writeHead(count === 1 ? 500 : 404).end(JSON.stringify({ error: 'absent' }));
    else response.writeHead(count === 1 ? 503 : 200).end(exchange.body);
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const listening = server.address();
  assert.ok(listening && typeof listening !== 'string');
  const reference = { provider: 'harvest', name: 'harvest' };
  const provider = new Client(
    { baseUrl: `http://127.0.0.1:${listening.port}/v2`, accountId: '123' },
    new StaticCredentialProvider([[reference, { apiKey: new SecretString('test-secret-key') }]]),
  );
  const connection = newConnection(provider, reference);
  const flow = new HarvestAccountReadFlow(connection);
  const deletion = new HarvestAccountDeletionFlow(connection);
  const registry = new Registry(isDeletion ? [deletion] : [flow]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-harvest-records-'));
  const cache = openBlobCache({ directory, maxBytes: 64 << 20 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new DexClient(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await Promise.all(
      cases.map(async (scenario) => {
        const id = `harvest-ts-${scenario.operation}-${randomUUID()}`;
        const { id: recordId, clientId, projectId, ...page } = scenario.input;
        if (isDeletion) {
          assert.ok(recordId);
          await client.startFlow(deletion, id, {
            operation: scenario.operation,
            id: JSON.stringify(recordId),
          });
        } else
          await client.startFlow(flow, id, {
            operation: scenario.operation,
            ...page,
            ...(recordId === undefined ? {} : { id: JSON.stringify(recordId) }),
            ...(clientId === undefined ? {} : { clientId: JSON.stringify(clientId) }),
            ...(projectId === undefined ? {} : { projectId: JSON.stringify(projectId) }),
          });
        const result = await client.waitForFlow(id, 60_000);
        assert.equal(result.status, 'completed', result.errorMessage);
        assert.deepEqual(result.singleOutput(exactIntegerJSONCodec<unknown>()), scenario.expected.output);
      }),
    );
    assert.equal(counts.size, cases.length);
    for (const count of counts.values()) assert.equal(count, 2);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}
const address = process.env.DEX_FLOW_SERVICE_ADDRESS ?? '127.0.0.1:8801';
await verifyAccountReads(address);
await verifyAccountReads(address, true);
