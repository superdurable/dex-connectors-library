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
import {
  MailgunClient,
  newConnection,
  type DomainsOutput,
  parseExactIntegerJSON,
  exactIntegerJSONCodec,
  ListDomainsInputSchema,
} from '../../src/index.js';
import { ConnectionName, ListDomainsFlow } from '../../examples/list-domains/flow/workflow.js';

it('preserves a full-width page offset and account count across Dex Steps', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const requests: string[] = [];
  const server = createServer((request, response) => {
    requests.push(`${request.method} ${request.url}`);
    if (request.url !== '/v4/domains?limit=20&skip=9223372036854775806') {
      response.writeHead(400).end();
      return;
    }
    response
      .writeHead(200, { 'Content-Type': 'application/json' })
      .end('{"items":[],"total_count":9223372036854775807}');
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Mailgun fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-mailgun-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new MailgunClient(
    { baseUrl: `http://127.0.0.1:${address.port}` },
    {
      resolve: async () => ({ apiKey: new SecretString('test-key-123') }),
    },
  );
  const flow = new ListDomainsFlow(newConnection(provider, { provider: 'mailgun', name: ConnectionName }));
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const successId = `mailgun-domains-${randomUUID()}`;
    const selection = ListDomainsInputSchema.parse(
      parseExactIntegerJSON('{"skip":9223372036854775806,"limit":20}'),
    );
    await client.startFlow(flow, successId, selection);
    const result = await client.waitForFlow(successId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    const page = result.singleOutput(exactIntegerJSONCodec<DomainsOutput>());
    expect(JSON.stringify(page.totalCount)).toBe('9223372036854775807');
    expect(requests).toEqual(['GET /v4/domains?limit=20&skip=9223372036854775806']);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}, 90_000);
