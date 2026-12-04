// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { OracleNetSuiteClient } from '../../src/client.js';
import { exactIntegerJSONCodec, parseExactIntegerJSON, newConnection, CreateCustomerInputSchema, CreateVendorInputSchema, GetCustomerInputSchema, GetVendorInputSchema, ListCustomersInputSchema, ListVendorsInputSchema, UpdateCustomerInputSchema, UpdateVendorInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/customer-inspection/flow.js';
import { ListCustomersFlow, CreateCustomerFlow, UpdateCustomerFlow, DeleteCustomerFlow, ListVendorsFlow, GetVendorFlow, CreateVendorFlow, UpdateVendorFlow, DeleteVendorFlow } from '../../examples/customer-inspection/operations.js';

interface ResourceScenario {
  name: string;
  operation: string;
  input: unknown;
  expected: { output: unknown };
  exchanges: {
    method: string;
    path: string;
    query?: Record<string, string[]>;
    requestHeaders: Record<string, string[]>;
    requestBody?: unknown;
    status: number;
    headers: Record<string, string[]>;
    body: string;
  }[];
}

it('runs NetSuite Flows and confirms ambiguous creates by external ID', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../../conformance/connectors/oracle/netsuite/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'listCustomers-exact-integer-pagination',
    'createCustomer-read-back',
    'updateCustomer-updated',
    'deleteCustomer-deleted',
    'listVendors-listed',
    'getVendor-found',
    'createVendor-read-back',
    'updateVendor-updated',
    'deleteVendor-deleted',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const pending: ResourceScenario['exchanges'] = [];
  const externalIDs = new Map<string, string>();
  const provider = new OracleNetSuiteClient({
    baseUrl: 'http://127.0.0.1:12345',
    authorizationEndpoint: 'http://127.0.0.1:12345/authorize',
    tokenEndpoint: 'http://127.0.0.1:12345/token',
  }, {
    resolve: async () => ({
      oauthClientId: 'synthetic-client-id', oauthClientSecret: new SecretString('synthetic-client-secret'),
      accessToken: new SecretString('test-oracle-netsuite-token'), refreshToken: new SecretString('synthetic-refresh-token'),
    }),
  }, {
    send: async request => {
      const response = pending.shift();
      if (!response) throw new TypeError('no NetSuite fixture for this request');
      const url = new URL(request.url);
      expect(request.method).toBe(response.method);
      let expectedPath = response.path;
      for (const [recorded, actual] of externalIDs) expectedPath = expectedPath.replace(recorded, actual);
      expect(decodeURIComponent(url.pathname)).toBe(expectedPath);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body = request.body ? parseExactIntegerJSON(Buffer.from(request.body).toString()) : undefined;
      let expectedBody = response.requestBody;
      if (typeof expectedBody === 'object' && expectedBody !== null && 'externalId' in expectedBody) {
        const recorded = String(expectedBody.externalId), actual = (body as { externalId: string }).externalId;
        expect(actual).toMatch(/^dex-[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/);
        if (externalIDs.has(recorded)) expect(actual).toBe(externalIDs.get(recorded));
        externalIDs.set(recorded, actual);
        expectedBody = { ...expectedBody, externalId: actual };
      }
      expect(body).toEqual(expectedBody);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      expect(headers.get('idempotency-key')).toBeUndefined();
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'oracle-netsuite', name: ConnectionName });
  const listCustomers = new ListCustomersFlow(connection);
  const createCustomer = new CreateCustomerFlow(connection);
  const updateCustomer = new UpdateCustomerFlow(connection);
  const deleteCustomer = new DeleteCustomerFlow(connection);
  const listVendors = new ListVendorsFlow(connection);
  const getVendor = new GetVendorFlow(connection);
  const createVendor = new CreateVendorFlow(connection);
  const updateVendor = new UpdateVendorFlow(connection);
  const deleteVendor = new DeleteVendorFlow(connection);
  const registry = new Registry([
    listCustomers,
    createCustomer,
    updateCustomer,
    deleteCustomer,
    listVendors,
    getVendor,
    createVendor,
    updateVendor,
    deleteVendor
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-oracle-netsuite-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, listCustomers, ListCustomersInputSchema.parse, cases.get('listCustomers')!, pending);
    await verifyFlow(client, createCustomer, CreateCustomerInputSchema.parse, cases.get('createCustomer')!, pending);
    await verifyFlow(client, updateCustomer, UpdateCustomerInputSchema.parse, cases.get('updateCustomer')!, pending);
    await verifyFlow(client, deleteCustomer, GetCustomerInputSchema.parse, cases.get('deleteCustomer')!, pending);
    await verifyFlow(client, listVendors, ListVendorsInputSchema.parse, cases.get('listVendors')!, pending);
    await verifyFlow(client, getVendor, GetVendorInputSchema.parse, cases.get('getVendor')!, pending);
    await verifyFlow(client, createVendor, CreateVendorInputSchema.parse, cases.get('createVendor')!, pending);
    await verifyFlow(client, updateVendor, UpdateVendorInputSchema.parse, cases.get('updateVendor')!, pending);
    await verifyFlow(client, deleteVendor, GetVendorInputSchema.parse, cases.get('deleteVendor')!, pending);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario,
  pending: ResourceScenario['exchanges']) {
  pending.push(...scenario.exchanges);
  const flowID = `oracle-netsuite-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput(exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
  expect(pending).toHaveLength(0);
}
