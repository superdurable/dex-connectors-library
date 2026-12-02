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
import { SpreadsheetClient } from '../../src/client.js';
import { newConnection, AppendRowInputSchema, ClearValuesInputSchema, CreateSheetInputSchema, CreateSpreadsheetInputSchema, DeleteSheetInputSchema, DeleteSpreadsheetInputSchema, GetSpreadsheetInputSchema, UpdateRowInputSchema, type Credentials } from '../../src/index.js';
import { ConnectionName } from '../../examples/upsert-contact/flow/workflow.js';
import { GetSpreadsheetFlow, CreateSpreadsheetFlow, DeleteSpreadsheetFlow, CreateSheetFlow, DeleteSheetFlow, ClearValuesFlow, AppendRowFlow, UpdateRowFlow } from '../../examples/upsert-contact/operations.js';

interface RequestBody {
  requests?: Array<{ addSheet?: { properties: { sheetId: number } } }>;
}

interface ResourceScenario {
  name: string;
  operation: string;
  input: unknown;
  exchanges: {
    path: string;
    query?: Record<string, string[]>;
    body: string;
    headers: Record<string, string>;
    method: string;
    status: number;
    requestBody?: RequestBody;
    requestHeaders: Record<string, string[]>;
  }[];
  expected: { output: unknown };
}

it('runs all GoogleSheets operation Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../../conformance/connectors/google/spreadsheet/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames: Record<string, string> = {"getSpreadsheet": "getSpreadsheet-success", "createSpreadsheet": "createSpreadsheet-success", "deleteSpreadsheet": "deleteSpreadsheet-success", "createSheet": "createSheet-success", "deleteSheet": "deleteSheet-success", "clearValues": "clearValues-success", "appendRow": "appendRow-success", "updateRow": "updateRow-success"};
  const cases = new Map(scenarios.filter(scenario =>
    scenario.name === sampleNames[scenario.operation],
  ).map(scenario => [
    'GoogleSheets' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  function requestKey(method: string, path: string, body: RequestBody | undefined): string {
    const batchKind = path.endsWith(':batchUpdate') ? Object.keys(body?.requests?.[0] ?? {})[0] : '';
    return `${method} ${path.replace(/^\/v4/, '')} ${batchKind ?? ''}`;
  }
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [requestKey(exchange.method, exchange.path, exchange.requestBody), exchange];
  }));
  const received: string[] = [];
  const tabIds: number[] = [];
  const appendTarget = "POST /spreadsheets/sheet-id/values/'Contacts':append ";
  const credential: Credentials = {
    oauthClientId: 'fixture.apps.googleusercontent.com',
    oauthClientSecret: new SecretString('fixture-client-secret'),
    accessToken: new SecretString('sheets-token'),
    refreshToken: new SecretString('fixture-refresh-token'),
  };
  const provider = new SpreadsheetClient({ endpoint: 'http://127.0.0.1:12345/v4', driveBaseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => credential,
    resolveWithRefresh: async () => credential,
  }, {
    send: async request => {
      const url = new URL(request.url);
      const body = request.body ? JSON.parse(Buffer.from(request.body).toString()) as RequestBody : undefined;
      const target = requestKey(request.method, decodeURIComponent(url.pathname), body);
      const response = replies.get(target);
      if (!response) throw new Error('no Go fixture for ' + url.pathname);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        if (header === 'X-Idempotency-Key') expect(headers.get(header.toLowerCase())).toMatch(/^[0-9a-f-]{36}$/);
        else expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      let responseBody = response.body;
      const submittedTab = body?.requests?.[0]?.addSheet?.properties;
      if (submittedTab) {
        expect(Number.isSafeInteger(submittedTab.sheetId)).toBe(true);
        expect(submittedTab.sheetId).toBeGreaterThanOrEqual(0);
        tabIds.push(submittedTab.sheetId);
        const reply = JSON.parse(responseBody) as { replies: NonNullable<RequestBody['requests']> };
        reply.replies[0]!.addSheet!.properties.sheetId = submittedTab.sheetId;
        responseBody = JSON.stringify(reply);
        submittedTab.sheetId = response.requestBody!.requests![0]!.addSheet!.properties.sheetId;
      }
      expect(body).toEqual(response.requestBody);
      received.push(target);
      if (target === appendTarget && received.filter(item => item === target).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: response.headers, body: Buffer.from(responseBody) };
    },
  });
  const connection = newConnection(provider, { provider: 'google', name: ConnectionName });
  const getSpreadsheet = new GetSpreadsheetFlow(connection);
  const createSpreadsheet = new CreateSpreadsheetFlow(connection);
  const deleteSpreadsheet = new DeleteSpreadsheetFlow(connection);
  const createSheet = new CreateSheetFlow(connection);
  const deleteSheet = new DeleteSheetFlow(connection);
  const clearValues = new ClearValuesFlow(connection);
  const appendRow = new AppendRowFlow(connection);
  const updateRow = new UpdateRowFlow(connection);
  const registry = new Registry([
    getSpreadsheet,
    createSpreadsheet,
    deleteSpreadsheet,
    createSheet,
    deleteSheet,
    clearValues,
    appendRow,
    updateRow,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-google-sheets-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, getSpreadsheet, GetSpreadsheetInputSchema.parse, cases, tabIds);
    await verifyResourceFlow(client, createSpreadsheet, CreateSpreadsheetInputSchema.parse, cases, tabIds);
    await verifyResourceFlow(client, deleteSpreadsheet, DeleteSpreadsheetInputSchema.parse, cases, tabIds);
    await verifyResourceFlow(client, createSheet, CreateSheetInputSchema.parse, cases, tabIds);
    await verifyResourceFlow(client, deleteSheet, DeleteSheetInputSchema.parse, cases, tabIds);
    await verifyResourceFlow(client, clearValues, ClearValuesInputSchema.parse, cases, tabIds);
    await verifyResourceFlow(client, appendRow, AppendRowInputSchema.parse, cases, tabIds);
    await verifyResourceFlow(client, updateRow, UpdateRowInputSchema.parse, cases, tabIds);
    expect(received.sort()).toEqual([...replies.keys(), appendTarget].sort());
    expect(tabIds).toHaveLength(1);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyResourceFlow<Input>(
  client: Client, flow: Flow<Input>, parse: (input: unknown) => Input,
  cases: ReadonlyMap<string, ResourceScenario>, tabIds: readonly number[],
): Promise<void> {
  const scenario = cases.get(flow.getFlowType());
  if (!scenario) throw new Error('no Go fixture for ' + flow.getFlowType());
  const flowId = 'google-sheets-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  const expected = scenario.operation === 'createSheet'
    ? { ...(scenario.expected.output as object), sheetId: tabIds[0] }
    : scenario.expected.output;
  expect(result.singleOutput<unknown>()).toEqual(expected);
}
