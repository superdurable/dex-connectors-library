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
import { HarvestAccountUpdateFlow, type AccountUpdate } from '../account-updates/flow.js';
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
    status: number;
    body: string;
    requestBody?: unknown;
    query?: Record<string, string[]>;
    requestHeaders: Record<string, string[]>;
  }[];
}

/** Verify each public query and its retry in a local Dex Flow. */
export async function verifyAccountReads(
  address: string,
  method: 'GET' | 'DELETE' | 'PATCH' = 'GET',
): Promise<void> {
  const fixture =
    process.env.CONNECTOR_CONFORMANCE_FIXTURE ??
    new URL('../../../../../conformance/connectors/harvest/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(await readFile(fixture, 'utf8')) as {
    scenarios: ReadScenario[];
  };
  const cases = scenarios.filter((s) => {
    if (s.operation === 'stopTimeEntry')
      return (
        method === 'PATCH' &&
        ['stopTimeEntry-reconcile-after-unknown', 'stopTimeEntry-readback-running'].includes(s.name)
      );
    const wide =
      method === 'DELETE' || s.operation === 'getClient' || (method === 'PATCH' && s.input.id !== undefined);
    return s.name === s.operation + (wide ? '-wide-id' : '-success') && s.exchanges[0]?.method === method;
  });
  assert.equal(cases.length, { GET: 20, DELETE: 10, PATCH: 12 }[method]);
  const scripts = new Map<string, ReadScenario['exchanges']>();
  const routes = new Map<string, string>();
  const counts = new Map<string, number>();
  for (const scenario of cases) {
    const reply = scenario.exchanges[0]!;
    const script =
      scenario.operation === 'stopTimeEntry'
        ? scenario.exchanges
        : method === 'DELETE'
          ? [
              { ...reply, status: 500 },
              { ...reply, status: 404, body: '{"error":"absent"}' },
            ]
          : [{ ...reply, status: 503 }, reply];
    scripts.set(scenario.name, script);
    for (const exchange of script) routes.set(exchange.method + ' ' + exchange.path, scenario.name);
  }
  const server = createServer(async (request, response) => {
    try {
      const url = new URL(request.url ?? '/', 'http://localhost');
      const path = url.pathname.replace(/^\/v2/, '');
      const name = routes.get(request.method + ' ' + path);
      assert.ok(name);
      const count = counts.get(name) ?? 0;
      const exchange = scripts.get(name)?.[count];
      assert.ok(exchange);
      assert.equal(path, exchange.path);
      assert.equal(request.method, exchange.method);
      const chunks: Buffer[] = [];
      for await (const chunk of request) chunks.push(Buffer.from(chunk));
      const body = Buffer.concat(chunks);
      if (exchange.requestBody === undefined) {
        assert.equal(body.length, 0);
        assert.equal(request.headers['content-type'], undefined);
      } else assert.deepEqual(parseExactIntegerJSON(body.toString()), exchange.requestBody);
      assert.deepEqual(
        Object.fromEntries(
          [...new Set(url.searchParams.keys())].map((key) => [key, url.searchParams.getAll(key)]),
        ),
        exchange.query ?? {},
      );
      for (const [key, values] of Object.entries(exchange.requestHeaders))
        assert.equal(request.headers[key.toLowerCase()], values[0]);
      counts.set(name, count + 1);
      response.writeHead(exchange.status).end(exchange.body);
    } catch (error) {
      response.writeHead(400).end();
      throw error;
    }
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
  const update = new HarvestAccountUpdateFlow(connection);
  const registry = new Registry(method === 'PATCH' ? [update] : method === 'DELETE' ? [deletion] : [flow]);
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
        if (method === 'DELETE') {
          assert.ok(recordId);
          await client.startFlow(deletion, id, {
            operation: scenario.operation,
            id: JSON.stringify(recordId),
          });
        } else if (method === 'PATCH') {
          const args = Object.fromEntries(
            Object.entries(scenario.input).map(([key, value]) => [
              key,
              ['id', 'taskId', 'projectId'].includes(key) ? JSON.stringify(value) : value,
            ]),
          );
          await client.startFlow(update, id, {
            operation: scenario.operation,
            ...args,
          } satisfies AccountUpdate);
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
    for (const [name, script] of scripts) assert.equal(counts.get(name), script.length);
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
await verifyAccountReads(address, 'DELETE');
await verifyAccountReads(address, 'PATCH');
