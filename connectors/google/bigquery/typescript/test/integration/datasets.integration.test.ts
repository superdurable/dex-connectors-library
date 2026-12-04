// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { BigQueryClient } from '../../src/client.js';
import { newConnection, type DatasetsPage, GetDatasetInputSchema, ListTablesInputSchema, GetTableInputSchema, ListTableRowsInputSchema, RunReadQueryInputSchema, GetQueryResultsInputSchema } from '../../src/index.js';
import { ConnectionName, DatasetsFlow } from '../../examples/datasets/flow.js';
import {
  GetDatasetFlow,
  ListTablesFlow,
  GetTableFlow,
  ListTableRowsFlow,
  RunReadQueryFlow,
  GetQueryResultsFlow,
} from '../../examples/datasets/operations.js';

it('retries a provider 503 and persists datasets through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Bearer synthetic-google-bigquery-token') { response.writeHead(401).end(); return; }
    const requestURL = new URL(request.url ?? '', 'http://127.0.0.1');
    if (requestURL.pathname !== '/bigquery/v2/projects/sample-project/datasets' || requestURL.searchParams.get('maxResults') !== '100') { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({ datasets: [{ datasetReference: { datasetId: 'sample_dataset', projectId: 'sample-project' }, friendlyName: 'Sample Dataset' }], nextPageToken: null }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Datasets fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-google-bigquery-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new BigQueryClient({ baseUrl: `http://127.0.0.1:${address.port}` }, {
    resolve: async () => ({ oauthClientId: 'synthetic-client', oauthClientSecret: new SecretString('synthetic-secret'), accessToken: new SecretString('synthetic-google-bigquery-token'), refreshToken: new SecretString('synthetic-refresh') }),
  });
  const connection = newConnection(provider, { provider: 'google-bigquery', name: ConnectionName });
  const flow = new DatasetsFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `google-bigquery-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { projectId: 'sample-project' });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<DatasetsPage>().datasets?.[0]?.id).toBe('sample_dataset');
    expect(attempts).toBe(2);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);

interface ResourceScenario {
  name: string;
  operation: string;
  input: unknown;
  exchanges: {
    path: string;
    query?: Record<string, string[]>;
    body: string;
    method: string;
    requestBody?: unknown;
  }[];
  expected: { output: unknown };
}

it('runs all new BigQuery read Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../../conformance/connectors/google/bigquery/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const cases = new Map(scenarios.filter(scenario =>
    [scenario.operation + '-found', scenario.operation + '-listed', scenario.operation + '-completed'].includes(scenario.name),
  ).map(scenario => [
    'BigQuery' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => [scenario.exchanges[0]!.path, scenario.exchanges[0]!]));
  let resultAttempts = 0;
  const provider = new BigQueryClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({
      oauthClientId: 'synthetic-client',
      oauthClientSecret: new SecretString('synthetic-secret'),
      accessToken: new SecretString('synthetic-bigquery-token'),
      refreshToken: new SecretString('synthetic-refresh'),
    }),
  }, {
    send: async request => {
      expect(request.headers?.Authorization).toBe('Bearer synthetic-bigquery-token');
      const url = new URL(request.url);
      const response = replies.get(url.pathname);
      if (!response) throw new Error('no Go fixture for ' + url.pathname);
      expect(Object.fromEntries(url.searchParams)).toEqual(Object.fromEntries(
        Object.entries(response.query ?? {}).map(([name, values]) => [name, values[0]]),
      ));
      expect(request.method).toBe(response.method);
      if (request.method === 'POST') {
        expect(request.headers?.['Content-Type']).toBe('application/json');
        expect(JSON.parse(Buffer.from(request.body ?? []).toString())).toEqual(response.requestBody);
      }
      if (url.pathname.includes('/queries/') && ++resultAttempts === 1)
        return { status: 503, headers: {}, body: new Uint8Array() };
      return { status: 200, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'google-bigquery', name: ConnectionName });
  const getDataset = new GetDatasetFlow(connection);
  const listTables = new ListTablesFlow(connection);
  const getTable = new GetTableFlow(connection);
  const listTableRows = new ListTableRowsFlow(connection);
  const runReadQuery = new RunReadQueryFlow(connection);
  const getQueryResults = new GetQueryResultsFlow(connection);
  const registry = new Registry([
    getDataset,
    listTables,
    getTable,
    listTableRows,
    runReadQuery,
    getQueryResults,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-google-bigquery-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, getDataset, GetDatasetInputSchema.parse, cases);
    await verifyResourceFlow(client, listTables, ListTablesInputSchema.parse, cases);
    await verifyResourceFlow(client, getTable, GetTableInputSchema.parse, cases);
    await verifyResourceFlow(client, listTableRows, ListTableRowsInputSchema.parse, cases);
    await verifyResourceFlow(client, runReadQuery, RunReadQueryInputSchema.parse, cases);
    await verifyResourceFlow(client, getQueryResults, GetQueryResultsInputSchema.parse, cases);
    expect(resultAttempts).toBe(2);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyResourceFlow<Input>(
  client: Client, flow: Flow<Input>, parse: (input: unknown) => Input, cases: Map<string, ResourceScenario>,
): Promise<void> {
  const scenario = cases.get(flow.getFlowType());
  if (!scenario) throw new Error('no Go fixture for ' + flow.getFlowType());
  const flowId = 'google-bigquery-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
