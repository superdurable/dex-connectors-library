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
import { RecurlyClient } from '../../src/client.js';
import { exactIntegerJSONCodec, parseExactIntegerJSON, newConnection, CancelSubscriptionInputSchema, CreateAccountInputSchema, CreatePlanInputSchema, DeletePlanInputSchema, GetInvoiceInputSchema, GetPlanInputSchema, GetSubscriptionInputSchema, ListAccountsInputSchema, ListInvoicesInputSchema, ListPlansInputSchema, ListSubscriptionsInputSchema, ReactivateAccountInputSchema, ReactivateSubscriptionInputSchema, RenamePlanInputSchema, SetAccountTimeZoneInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/account-inspection/flow.js';
import { ListInvoicesFlow, GetInvoiceFlow, ListPlansFlow, GetPlanFlow, CreatePlanFlow, RenamePlanFlow, DeletePlanFlow, ListSubscriptionsFlow, GetSubscriptionFlow, CancelSubscriptionFlow, ReactivateSubscriptionFlow, ListAccountsFlow, SetAccountTimeZoneFlow, ReactivateAccountFlow, CreateAccountFlow } from '../../examples/account-inspection/operations.js';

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

it('runs Recurly Flows and confirms a retried creation by its stable code', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/recurly/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set(
[
    "listInvoices-success",
    "getInvoice-success",
    "listPlans-success",
    "getPlan-success",
    "createPlan-duplicateCode",
    "renamePlan-success",
    "deletePlan-alreadyDeleted",
    "listSubscriptions-success",
    "getSubscription-success",
    "cancelSubscription-already",
    "reactivateSubscription-already",
    "listAccounts-success",
    "setAccountTimeZone-success",
    "reactivateAccount-alreadyActive",
    "createAccount-duplicateCode"
]
  );
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const pending: ResourceScenario['exchanges'] = [];
  const codes = new Map<string, string>();
  const provider = new RecurlyClient({ baseUrl: 'http://127.0.0.1:12345/api' }, {
    resolve: async () => ({ apiKey: new SecretString('sample-recurly-api-key') }),
  }, {
    send: async request => {
      const response = pending.shift();
      if (!response) throw new TypeError('no Recurly fixture for this request');
      const url = new URL(request.url);
      expect(request.method).toBe(response.method);
      expect(decodeURIComponent(url.pathname)).toBe(substituteCodes('/api' + response.path, codes));
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body = request.body ? parseExactIntegerJSON(Buffer.from(request.body).toString()) : undefined;
      let expectedBody = response.requestBody;
      if (typeof expectedBody === 'object' && expectedBody !== null && 'code' in expectedBody) {
        const recordedCode = String(expectedBody.code);
        const code = (body as { code: string }).code;
        const prefix = recordedCode.slice(0, recordedCode.lastIndexOf('_'));
        expect(code.slice(0, code.lastIndexOf('_'))).toBe(prefix);
        expect(code.slice(code.lastIndexOf('_') + 1)).toMatch(/^[0-9a-f]{32}$/);
        if (codes.has(recordedCode)) expect(code).toBe(codes.get(recordedCode));
        codes.set(recordedCode, code);
        expectedBody = { ...expectedBody, code };
      }
      expect(body).toEqual(expectedBody);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      expect(headers.get('idempotency-key')).toBeUndefined();
      return { status: response.status, headers: response.headers, body: Buffer.from(substituteCodes(response.body, codes)) };
    },
  });
  const connection = newConnection(provider, { provider: 'recurly', name: ConnectionName });
  const listInvoices = new ListInvoicesFlow(connection);
  const getInvoice = new GetInvoiceFlow(connection);
  const listPlans = new ListPlansFlow(connection);
  const getPlan = new GetPlanFlow(connection);
  const createPlan = new CreatePlanFlow(connection);
  const renamePlan = new RenamePlanFlow(connection);
  const deletePlan = new DeletePlanFlow(connection);
  const listSubscriptions = new ListSubscriptionsFlow(connection);
  const getSubscription = new GetSubscriptionFlow(connection);
  const cancelSubscription = new CancelSubscriptionFlow(connection);
  const reactivateSubscription = new ReactivateSubscriptionFlow(connection);
  const listAccounts = new ListAccountsFlow(connection);
  const setAccountTimeZone = new SetAccountTimeZoneFlow(connection);
  const reactivateAccount = new ReactivateAccountFlow(connection);
  const createAccount = new CreateAccountFlow(connection);
  const registry = new Registry([listInvoices, getInvoice, listPlans, getPlan, createPlan, renamePlan, deletePlan, listSubscriptions, getSubscription, cancelSubscription, reactivateSubscription, listAccounts, setAccountTimeZone, reactivateAccount, createAccount]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-recurly-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, listInvoices, ListInvoicesInputSchema.parse, cases.get('listInvoices')!, pending, codes);
    await verifyFlow(client, getInvoice, GetInvoiceInputSchema.parse, cases.get('getInvoice')!, pending, codes);
    await verifyFlow(client, listPlans, ListPlansInputSchema.parse, cases.get('listPlans')!, pending, codes);
    await verifyFlow(client, getPlan, GetPlanInputSchema.parse, cases.get('getPlan')!, pending, codes);
    pending.push({ ...cases.get('createPlan')!.exchanges[0]!, status: 500, headers: {}, body: '' });
    await verifyFlow(client, createPlan, CreatePlanInputSchema.parse, cases.get('createPlan')!, pending, codes);
    await verifyFlow(client, renamePlan, RenamePlanInputSchema.parse, cases.get('renamePlan')!, pending, codes);
    await verifyFlow(client, deletePlan, DeletePlanInputSchema.parse, cases.get('deletePlan')!, pending, codes);
    await verifyFlow(client, listSubscriptions, ListSubscriptionsInputSchema.parse, cases.get('listSubscriptions')!, pending, codes);
    await verifyFlow(client, getSubscription, GetSubscriptionInputSchema.parse, cases.get('getSubscription')!, pending, codes);
    await verifyFlow(client, cancelSubscription, CancelSubscriptionInputSchema.parse, cases.get('cancelSubscription')!, pending, codes);
    await verifyFlow(client, reactivateSubscription, ReactivateSubscriptionInputSchema.parse, cases.get('reactivateSubscription')!, pending, codes);
    await verifyFlow(client, listAccounts, ListAccountsInputSchema.parse, cases.get('listAccounts')!, pending, codes);
    await verifyFlow(client, setAccountTimeZone, SetAccountTimeZoneInputSchema.parse, cases.get('setAccountTimeZone')!, pending, codes);
    await verifyFlow(client, reactivateAccount, ReactivateAccountInputSchema.parse, cases.get('reactivateAccount')!, pending, codes);
    await verifyFlow(client, createAccount, CreateAccountInputSchema.parse, cases.get('createAccount')!, pending, codes);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario,
  pending: ResourceScenario['exchanges'], codes: ReadonlyMap<string, string>) {
  pending.push(...scenario.exchanges);
  const flowID = `recurly-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  const expected = parseExactIntegerJSON(substituteCodes(JSON.stringify(scenario.expected.output), codes));
  expect(result.singleOutput(exactIntegerJSONCodec<unknown>())).toEqual(expected);
  expect(pending).toHaveLength(0);
}

function substituteCodes(text: string, codes: ReadonlyMap<string, string>): string {
  for (const [recorded, actual] of codes) text = text.replaceAll(recorded, actual);
  return text;
}
