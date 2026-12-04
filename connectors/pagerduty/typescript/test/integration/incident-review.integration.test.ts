// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { PagerDutyClient, newConnection, ListIncidentNotesInputSchema, ListLogEntriesInputSchema, GetLogEntryInputSchema, GetUserInputSchema, UpdateIncidentInputSchema, CreateIncidentInputSchema, CreateIncidentNoteInputSchema, type Incident, type IncidentPage } from '../../src/index.js';
import { ConnectionName, IncidentLookupFlow, IncidentReviewFlow } from '../../examples/incident-review/flow/workflow.js';
import { ListIncidentNotesFlow, ListLogEntriesFlow, GetLogEntryFlow, GetUserFlow, UpdateIncidentFlow, CreateIncidentFlow, CreateIncidentNoteFlow } from '../../examples/incident-review/operations.js';

it('classifies oversized provider errors and retries through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const requests: string[] = [];
  let hasRateLimited = false;
  const server = createServer((request, response) => {
    requests.push(`${request.method} ${request.url}`);
    if (request.headers.authorization !== 'Token token=test-secret-token') { response.writeHead(401).end(); return; }
    if (request.url?.includes('offset=2')) { response.writeHead(403).end('x'.repeat(2_048)); return; }
    if (request.url?.includes('offset=3') && !hasRateLimited) { hasRateLimited = true; response.writeHead(429).end('x'.repeat(2_048)); return; }
    if (request.url === '/incidents/missing') { response.writeHead(404).end('x'.repeat(2_048)); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' });
    if (request.url === '/incidents/P123456') { response.end(JSON.stringify({ incident: { id: 'P123456', title: 'API latency', status: 'triggered' } })); return; }
    response.end(JSON.stringify({ incidents: [{ id: 'P123456', title: 'API latency', status: 'triggered' }], limit: 25, offset: 1, more: false }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('PagerDuty fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-pagerduty-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new PagerDutyClient({ baseUrl: `http://127.0.0.1:${address.port}`, maxResponseBytes: 1_024 }, {
    resolve: async () => ({ apiKey: new SecretString('test-secret-token') }),
  });
  const connection = newConnection(provider, { provider: 'pagerduty', name: ConnectionName });
  const flow = new IncidentReviewFlow(connection);
  const lookupFlow = new IncidentLookupFlow(connection);
  const registry = new Registry([flow, lookupFlow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const successId = `pagerduty-list-${randomUUID()}`;
    await client.startFlow(flow, successId, { limit: 25, offset: 1 });
    const success = await client.waitForFlow(successId, 60_000);
    expect(success.status, success.errorMessage).toBe('completed');
    expect(success.singleOutput<IncidentPage>().incidents?.[0]?.id).toBe('P123456');
    const lookupId = `pagerduty-lookup-${randomUUID()}`;
    await client.startFlow(lookupFlow, lookupId, { id: 'P123456' });
    const lookedUp = await client.waitForFlow(lookupId, 60_000);
    expect(lookedUp.status, lookedUp.errorMessage).toBe('completed');
    expect(lookedUp.singleOutput<Incident>().title).toBe('API latency');
    const rejectedId = `pagerduty-rejected-${randomUUID()}`;
    await client.startFlow(flow, rejectedId, { limit: 25, offset: 2 });
    const rejected = await client.waitForFlow(rejectedId, 60_000);
    expect(rejected.status).toBe('failed');
    expect(rejected.errorMessage).toContain('providerRejected');
    const retryId = `pagerduty-retry-${randomUUID()}`;
    await client.startFlow(flow, retryId, { limit: 25, offset: 3 });
    const retried = await client.waitForFlow(retryId, 60_000);
    expect(retried.status, retried.errorMessage).toBe('completed');
    const missingId = `pagerduty-missing-${randomUUID()}`;
    await client.startFlow(lookupFlow, missingId, { id: 'missing' });
    const missing = await client.waitForFlow(missingId, 60_000);
    expect(missing.status).toBe('failed');
    expect(missing.errorMessage).toContain('notFound');
    expect(requests).toHaveLength(6);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 90_000);

interface ResourceScenario {
  name: string;
  operation: string;
  input: unknown;
  exchanges: {
    path: string;
    query?: Record<string, string[]>;
    body: string;
    method: string;
    status: number;
    requestBody?: unknown;
    requestHeaders: Record<string, string[]>;
  }[];
  expected: { output: unknown };
}

it('runs all PagerDuty operation Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../conformance/connectors/pagerduty/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const operations = new Set(['listIncidentNotes', 'listLogEntries', 'getLogEntry', 'getUser', 'updateIncident', 'createIncident', 'createIncidentNote']);
  const cases = new Map(scenarios.filter(scenario =>
    operations.has(scenario.operation) && scenario.name === scenario.operation + '-success',
  ).map(scenario => [
    'PagerDuty' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  const incidentKeys: string[] = [];
  const provider = new PagerDutyClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ apiKey: new SecretString('test-secret-token') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const response = replies.get(`${request.method} ${url.pathname}`);
      if (!response) throw new Error('no Go fixture for ' + url.pathname);
      for (const [header, values] of Object.entries(response.requestHeaders)) expect(request.headers?.[header]).toBe(values[0]);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body = request.body ? JSON.parse(Buffer.from(request.body).toString()) as { incident?: { incident_key?: string } } : undefined;
      const createsIncident = request.method === 'POST' && url.pathname === '/incidents';
      if (createsIncident) {
        const incidentKey = body?.incident?.incident_key;
        if (!incidentKey || !body?.incident) throw new Error('incident key missing');
        expect(incidentKey).toMatch(/^[0-9a-f-]{36}$/u);
        incidentKeys.push(incidentKey);
        body.incident.incident_key = (response.requestBody as { incident: { incident_key: string } }).incident.incident_key;
      }
      expect(body).toEqual(response.requestBody);
      if (createsIncident && incidentKeys.length === 1) return { status: 503, headers: {}, body: new Uint8Array() };
      return { status: response.status, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'pagerduty', name: ConnectionName });
  const listIncidentNotes = new ListIncidentNotesFlow(connection);
  const listLogEntries = new ListLogEntriesFlow(connection);
  const getLogEntry = new GetLogEntryFlow(connection);
  const getUser = new GetUserFlow(connection);
  const updateIncident = new UpdateIncidentFlow(connection);
  const createIncident = new CreateIncidentFlow(connection);
  const createIncidentNote = new CreateIncidentNoteFlow(connection);
  const registry = new Registry([
    listIncidentNotes,
    listLogEntries,
    getLogEntry,
    getUser,
    updateIncident,
    createIncident,
    createIncidentNote,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-pagerduty-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, listIncidentNotes, ListIncidentNotesInputSchema.parse, cases);
    await verifyResourceFlow(client, listLogEntries, ListLogEntriesInputSchema.parse, cases);
    await verifyResourceFlow(client, getLogEntry, GetLogEntryInputSchema.parse, cases);
    await verifyResourceFlow(client, getUser, GetUserInputSchema.parse, cases);
    await verifyResourceFlow(client, updateIncident, UpdateIncidentInputSchema.parse, cases);
    await verifyResourceFlow(client, createIncident, CreateIncidentInputSchema.parse, cases);
    await verifyResourceFlow(client, createIncidentNote, CreateIncidentNoteInputSchema.parse, cases);
    expect(incidentKeys).toHaveLength(2);
    expect(incidentKeys[0]).toBe(incidentKeys[1]);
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
  const flowId = 'pagerduty-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
