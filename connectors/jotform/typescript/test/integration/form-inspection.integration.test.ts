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
import { JotformClient } from '../../src/client.js';
import { newConnection, CreateFormInputSchema, CreateSubmissionInputSchema, GetFormInputSchema, GetSubmissionInputSchema, ListFormSubmissionsInputSchema, UpdateFormTitleInputSchema, UpdateSubmissionInputSchema, type FormsPage } from '../../src/index.js';
import { ConnectionName, FormInspectionFlow } from '../../examples/form-inspection/flow.js';
import { GetFormFlow, ListFormSubmissionsFlow, CreateFormFlow, UpdateFormTitleFlow, DeleteFormFlow, CreateSubmissionFlow, UpdateSubmissionFlow, DeleteSubmissionFlow } from '../../examples/form-inspection/operations.js';

it('retries a provider 503 and persists the form page through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.apikey !== 'synthetic-api-key') { response.writeHead(401).end(); return; }
    if (request.url !== '/user/forms?offset=1&limit=2') { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({ responseCode: 200, content: [{ id: '241234567890123', title: 'Contact request', status: 'ENABLED' }] }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Jotform fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-jotform-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new JotformClient({ baseUrl: `http://127.0.0.1:${address.port}` }, {
    resolve: async () => ({ apiKey: new SecretString('synthetic-api-key') }),
  });
  const connection = newConnection(provider, { provider: 'jotform', name: ConnectionName });
  const flow = new FormInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `jotform-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { offset: 1, limit: 2 });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<FormsPage>().forms?.[0]?.id).toBe('241234567890123');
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
    status: number;
    requestBody?: unknown;
    form?: Record<string, string[]>;
    requestHeaders: Record<string, string[]>;
  }[];
  expected: { output: unknown };
}

it('runs all Jotform operation Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../conformance/connectors/jotform/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames: Record<string, string> = {"getForm": "getForm-found", "listFormSubmissions": "listFormSubmissions-listed", "createForm": "createForm-created", "updateFormTitle": "updateFormTitle-updated", "deleteForm": "deleteForm-deleted", "createSubmission": "createSubmission-created", "updateSubmission": "updateSubmission-updated", "deleteSubmission": "deleteSubmission-deleted"};
  const cases = new Map(scenarios.filter(scenario =>
    scenario.name === sampleNames[scenario.operation],
  ).map(scenario => [
    'Jotform' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  const received: string[] = [];
  const retryTarget = 'POST /form/123/submissions';
  const provider = new JotformClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ apiKey: new SecretString('test-key') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${url.pathname}`;
      const response = replies.get(target);
      if (!response) throw new Error('no Go fixture for ' + url.pathname);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) expect(headers.get(header.toLowerCase())).toBe(values[0]);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body = request.body ? Buffer.from(request.body).toString() : undefined;
      if (response.form) {
        const fields = new URLSearchParams(body);
        const expected = Object.entries(response.form).flatMap(([key, values]) => values.map(value => [key, value]));
        expect([...fields].sort()).toEqual(expected.sort());
      } else {
        const parsed: unknown = body === undefined ? undefined : JSON.parse(body);
        expect(parsed).toEqual(response.requestBody);
      }
      received.push(target);
      if (target === retryTarget && received.filter(item => item === target).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'jotform', name: ConnectionName });
  const getForm = new GetFormFlow(connection);
  const listFormSubmissions = new ListFormSubmissionsFlow(connection);
  const createForm = new CreateFormFlow(connection);
  const updateFormTitle = new UpdateFormTitleFlow(connection);
  const deleteForm = new DeleteFormFlow(connection);
  const createSubmission = new CreateSubmissionFlow(connection);
  const updateSubmission = new UpdateSubmissionFlow(connection);
  const deleteSubmission = new DeleteSubmissionFlow(connection);
  const registry = new Registry([
    getForm,
    listFormSubmissions,
    createForm,
    updateFormTitle,
    deleteForm,
    createSubmission,
    updateSubmission,
    deleteSubmission,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-jotform-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, getForm, GetFormInputSchema.parse, cases);
    await verifyResourceFlow(client, listFormSubmissions, ListFormSubmissionsInputSchema.parse, cases);
    await verifyResourceFlow(client, createForm, CreateFormInputSchema.parse, cases);
    await verifyResourceFlow(client, updateFormTitle, UpdateFormTitleInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteForm, GetFormInputSchema.parse, cases);
    await verifyResourceFlow(client, createSubmission, CreateSubmissionInputSchema.parse, cases);
    await verifyResourceFlow(client, updateSubmission, UpdateSubmissionInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteSubmission, GetSubmissionInputSchema.parse, cases);
    expect(received.sort()).toEqual([...replies.keys(), retryTarget].sort());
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
  const flowId = 'jotform-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
