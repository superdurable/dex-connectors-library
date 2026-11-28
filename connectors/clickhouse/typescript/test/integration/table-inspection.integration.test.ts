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
import { ClickHouseClient } from '../../src/client.js';
import { newConnection, type Credentials } from '../../src/index.js';
import { DatabaseDirectoryFlow } from '../../examples/table-inspection/database-directory.js';
import { ColumnInspectionFlow } from '../../examples/table-inspection/column-inspection.js';
import { ConnectionName, TableInspectionFlow } from '../../examples/table-inspection/flow.js';

it.each(['databases', 'tables', 'columns'] as const)(
  'retries a 503 and persists the %s page through Dex',
  async (catalog) => {
    const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
    if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
    const database = 'analytics';
    let attempts = 0;
    const server = createServer((request, response) => {
      if (
        request.headers['x-clickhouse-user'] !== 'reader' ||
        request.headers['x-clickhouse-key'] !== 'sample-clickhouse-password'
      ) {
        response.writeHead(401).end();
        return;
      }
      const url = new URL(request.url ?? '/', 'http://localhost');
      if (
        url.pathname !== '/' ||
        !url.searchParams.get('query')?.includes('system.' + catalog) ||
        (catalog !== 'databases' && url.searchParams.get('param_database') !== database) ||
        (catalog === 'columns' && url.searchParams.get('param_table') !== 'events')
      ) {
        response.writeHead(404).end();
        return;
      }
      attempts++;
      if (attempts === 1) {
        response.writeHead(503).end();
        return;
      }
      const data =
        catalog === 'databases'
          ? [{ name: 'analytics' }]
          : catalog === 'columns'
            ? [{ name: 'id', type: 'UInt64' }]
            : [{ name: 'events' }, { name: 'users' }];
      response
        .writeHead(200, { 'Content-Type': 'application/json' })
        .end(JSON.stringify({ data, rows: data.length }));
    });
    server.listen(0, '127.0.0.1');
    await once(server, 'listening');
    const address = server.address();
    if (!address || typeof address === 'string') throw new Error('ClickHouse fixture port unavailable');
    const directory = await mkdtemp(join(tmpdir(), 'dex-clickhouse-ts-integration-'));
    const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
    const credentials: Credentials = {
      username: 'reader',
      password: new SecretString('sample-clickhouse-password'),
    };
    const provider = new ClickHouseClient(
      { baseUrl: `http://127.0.0.1:${address.port}` },
      {
        resolve: async () => credentials,
      },
    );
    const connection = newConnection(provider, { provider: 'clickhouse', name: ConnectionName });
    const databases = new DatabaseDirectoryFlow(connection);
    const tables = new TableInspectionFlow(connection);
    const columns = new ColumnInspectionFlow(connection);
    const registry = new Registry([databases, tables, columns]);
    const worker = new Worker(registry, cache, { serverAddress: dexAddress });
    const client = new Client(registry, cache, { serverAddress: dexAddress });
    try {
      await worker.start();
      await worker.waitPullRegistered({ timeoutMs: 30_000 });
      const flowId = `clickhouse-typescript-${randomUUID()}`;
      if (catalog === 'databases') await client.startFlow(databases, flowId, {});
      else if (catalog === 'columns') await client.startFlow(columns, flowId, { database, table: 'events' });
      else await client.startFlow(tables, flowId, { database });
      const result = await client.waitForFlow(flowId, 60_000);
      expect(result.status, result.errorMessage).toBe('completed');
      const expected =
        catalog === 'databases'
          ? { names: ['analytics'], hasMore: false }
          : catalog === 'columns'
            ? { database, table: 'events', columns: [{ name: 'id', type: 'UInt64' }], hasMore: false }
            : { database, names: ['events', 'users'], hasMore: false };
      expect(result.singleOutput()).toEqual(expected);
      expect(attempts).toBe(2);
    } finally {
      await client.close();
      await worker.close();
      cache.close();
      await rm(directory, { recursive: true, force: true });
      await new Promise<void>((resolve) => server.close(() => resolve()));
    }
  },
  120_000,
);
