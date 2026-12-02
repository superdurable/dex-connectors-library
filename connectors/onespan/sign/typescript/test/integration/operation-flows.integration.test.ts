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
import { OneSpanSignClient } from '../../src/client.js';
import { exactIntegerJSONCodec, parseExactIntegerJSON, newConnection, AddSignerInputSchema, CreateDraftPackageInputSchema, DeletePackageInputSchema, GetSignerRoleInputSchema, ListPackagesInputSchema, ListSignerRolesInputSchema, RemoveSignerInputSchema, SendPackageInputSchema, TrashPackageInputSchema, UpdatePackageNameInputSchema, UpdateSignerInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/package-inspection/flow.js';
import { ListPackagesFlow, CreateDraftPackageFlow, UpdatePackageNameFlow, SendPackageFlow, TrashPackageFlow, DeletePackageFlow, ListSignerRolesFlow, GetSignerRoleFlow, AddSignerFlow, UpdateSignerFlow, RemoveSignerFlow } from '../../examples/package-inspection/operations.js';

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

it('runs OneSpan Sign Flows with retry and the send cap', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../../conformance/connectors/onespan/sign/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'listPackages-exact-integers',
    'createDraftPackage-success',
    'updatePackageName-success',
    'sendPackage-retry-then-sent',
    'trashPackage-success',
    'deletePackage-success',
    'listSignerRoles-success',
    'getSignerRole-success',
    'addSigner-success',
    'updateSigner-success',
    'removeSigner-success',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const pending: ResourceScenario['exchanges'] = [];
  const provider = new OneSpanSignClient({ baseUrl: 'http://127.0.0.1:12345/api' }, {
    resolve: async () => ({ apiKey: new SecretString('sample-onespan-sign-api-key') }),
  }, {
    send: async request => {
      const response = pending.shift();
      if (!response) throw new TypeError('no OneSpan Sign fixture for this request');
      const url = new URL(request.url);
      expect(request.method).toBe(response.method);
      expect(decodeURIComponent(url.pathname)).toBe('/api' + response.path);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body = request.body ? parseExactIntegerJSON(Buffer.from(request.body).toString()) : undefined;
      expect(body).toEqual(response.requestBody);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      expect(headers.get('idempotency-key')).toBeUndefined();
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'onespan-sign', name: ConnectionName });
  const listPackages = new ListPackagesFlow(connection);
  const createDraftPackage = new CreateDraftPackageFlow(connection);
  const updatePackageName = new UpdatePackageNameFlow(connection);
  const sendPackage = new SendPackageFlow(connection);
  const trashPackage = new TrashPackageFlow(connection);
  const deletePackage = new DeletePackageFlow(connection);
  const listSignerRoles = new ListSignerRolesFlow(connection);
  const getSignerRole = new GetSignerRoleFlow(connection);
  const addSigner = new AddSignerFlow(connection);
  const updateSigner = new UpdateSignerFlow(connection);
  const removeSigner = new RemoveSignerFlow(connection);
  const registry = new Registry([
    listPackages,
    createDraftPackage,
    updatePackageName,
    sendPackage,
    trashPackage,
    deletePackage,
    listSignerRoles,
    getSignerRole,
    addSigner,
    updateSigner,
    removeSigner
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-onespan-sign-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, listPackages, ListPackagesInputSchema.parse, cases.get('listPackages')!, pending);
    await verifyFlow(client, createDraftPackage, CreateDraftPackageInputSchema.parse, cases.get('createDraftPackage')!, pending);
    await verifyFlow(client, updatePackageName, UpdatePackageNameInputSchema.parse, cases.get('updatePackageName')!, pending);
    await verifyFlow(client, sendPackage, SendPackageInputSchema.parse, cases.get('sendPackage')!, pending);
    await verifyFlow(client, trashPackage, TrashPackageInputSchema.parse, cases.get('trashPackage')!, pending);
    await verifyFlow(client, deletePackage, DeletePackageInputSchema.parse, cases.get('deletePackage')!, pending);
    await verifyFlow(client, listSignerRoles, ListSignerRolesInputSchema.parse, cases.get('listSignerRoles')!, pending);
    await verifyFlow(client, getSignerRole, GetSignerRoleInputSchema.parse, cases.get('getSignerRole')!, pending);
    await verifyFlow(client, addSigner, AddSignerInputSchema.parse, cases.get('addSigner')!, pending);
    await verifyFlow(client, updateSigner, UpdateSignerInputSchema.parse, cases.get('updateSigner')!, pending);
    await verifyFlow(client, removeSigner, RemoveSignerInputSchema.parse, cases.get('removeSigner')!, pending);
    const sendCase = cases.get('sendPackage')!;
    const ambiguous = { ...sendCase.exchanges[0]!, status: 500 };
    pending.push(ambiguous, ambiguous, ambiguous);
    const flowID = `onespan-sign-send-cap-${randomUUID()}`;
    await client.startFlow(sendPackage, flowID, SendPackageInputSchema.parse(sendCase.input));
    const result = await client.waitForFlow(flowID, 30_000);
    expect(result.status).toBe('failed');
    expect(result.errorMessage).toContain('uncertain');
    expect(pending).toHaveLength(0);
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
  const flowID = `onespan-sign-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput(exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
  expect(pending).toHaveLength(0);
}
