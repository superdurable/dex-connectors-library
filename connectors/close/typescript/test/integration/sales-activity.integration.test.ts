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
import {
  CloseClient,
  exactIntegerJSONCodec,
  newConnection,
  parseExactIntegerJSON,
} from '@superdurable/connector-close';
import { expect, it } from 'vitest';
import {
  SalesActivityFlow,
  type SalesActivityRequest,
} from '../../examples/close-lookup/flow/sales-activity.js';

type RecordedSale = SalesActivityRequest & {
  name: string;
  exchanges: {
    method: string;
    path: string;
    query?: Record<string, string[]>;
    requestBody?: unknown;
    body: string;
    status: number;
  }[];
  expected: { output: unknown };
};

it('retains exact amounts, durations and offsets through all eight sales Steps and retries', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('Set DEX_FLOW_SERVICE_ADDRESS to a running Dex service');
  const path =
    process.env.CONNECTOR_CONFORMANCE_FIXTURE ??
    new URL('../../../../../conformance/connectors/close/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(await readFile(path, 'utf8')) as { scenarios: RecordedSale[] };
  const cases = scenarios.filter((row) => row.name === row.operation + '-exact-integer');
  expect(cases).toHaveLength(8);
  let current = cases[0]!;
  const requests: {
    method?: string | undefined;
    path: string;
    query: Record<string, string[]>;
    auth?: string | undefined;
    key?: string | string[] | undefined;
    body: unknown;
  }[] = [];
  const api = createServer(async (request, response) => {
    const url = new URL(request.url ?? '/', 'http://localhost');
    const chunks: Buffer[] = [];
    for await (const chunk of request) chunks.push(Buffer.from(chunk));
    const body = Buffer.concat(chunks).toString('utf8');
    const query = Object.fromEntries(
      Array.from(url.searchParams.keys(), (key) => [key, url.searchParams.getAll(key)]),
    );
    requests.push({
      method: request.method,
      path: url.pathname,
      query,
      auth: request.headers.authorization,
      key: request.headers['idempotency-key'],
      body: body ? parseExactIntegerJSON(body) : undefined,
    });
    const exchange = current.exchanges[0]!;
    if (requests.length === 1) response.writeHead(503).end();
    else response.writeHead(exchange.status).end(exchange.body);
  });
  api.listen(0, '127.0.0.1');
  await once(api, 'listening');
  const endpoint = api.address();
  if (!endpoint || typeof endpoint === 'string') throw new Error('Missing loopback address');
  const directory = await mkdtemp(join(tmpdir(), 'close-sales-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const connector = new CloseClient(
    { baseUrl: `http://127.0.0.1:${endpoint.port}/api/v1` },
    { resolve: async () => ({ apiKey: new SecretString('example-key') }) },
  );
  const flow = new SalesActivityFlow(newConnection(connector, { provider: 'close', name: 'close' }));
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30000 });
    for (const scenario of cases) {
      current = scenario;
      requests.length = 0;
      const flowId = 'close-sales-' + randomUUID();
      const { operation, input } = scenario;
      await client.startFlow(flow, flowId, { operation, input } as SalesActivityRequest);
      const result = await client.waitForFlow(flowId, 60000);
      expect(result.status, scenario.name + ' ' + result.errorMessage).toBe('completed');
      expect(result.singleOutput(exactIntegerJSONCodec()), scenario.name).toEqual(scenario.expected.output);
      const exchange = scenario.exchanges[0]!;
      const expected = {
        method: exchange.method,
        path: exchange.path,
        query: exchange.query ?? {},
        auth: 'Basic ZXhhbXBsZS1rZXk6',
        key: undefined,
        body: exchange.requestBody,
      };
      expect(requests, scenario.name).toEqual([expected, expected]);
    }
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => api.close(() => resolve()));
  }
}, 150000);
