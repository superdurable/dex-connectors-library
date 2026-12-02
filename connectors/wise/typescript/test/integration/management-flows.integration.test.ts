// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, jsonCodec, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { WiseClient } from '../../src/client.js';
import { newConnection, CancelTransferInputSchema, CreateBalanceInputSchema, CreateQuoteInputSchema, CreateTransferInputSchema, GetBalanceInputSchema, GetExchangeRatesInputSchema, GetProfileInputSchema, GetQuoteInputSchema, ListBalancesInputSchema, ListPayinCurrenciesInputSchema, ListProfilesInputSchema, ListRecipientsInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/transfer-inspection/flow.js';
import { ListProfilesFlow, GetProfileFlow, GetBalanceFlow, CreateBalanceFlow, ListBalancesFlow, ListAvailableBalanceCurrenciesFlow, ListPayinCurrenciesFlow, ListRecipientsFlow, GetExchangeRatesFlow, CreateQuoteFlow, GetQuoteFlow, CreateTransferFlow, CancelTransferFlow } from '../../examples/transfer-inspection/operations.js';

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

it('runs Wise Flows with idempotent retries and cancellation confirmation', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/wise/scenarios.json', import.meta.url);
  const { scenarios } = parseRecordedJSON(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'listProfiles-success',
    'getProfile-exact-provider-id',
    'getBalance-success',
    'createBalance-idempotentRetry',
    'listBalances-success',
    'listAvailableBalanceCurrencies-success',
    'listPayinCurrencies-success',
    'listRecipients-success',
    'getExchangeRates-success',
    'createQuote-exact-amount-resend',
    'getQuote-success',
    'createTransfer-idempotentRetry',
    'cancelTransfer-conflict-confirmed',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const pending: ResourceScenario['exchanges'] = [];
  const keys = new Map<string, string>();
  const provider = new WiseClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ apiToken: new SecretString('sample-wise-api-token') }),
  }, {
    send: async request => {
      const response = pending.shift();
      if (!response) throw new TypeError('no Wise fixture for this request');
      const url = new URL(request.url);
      expect(request.method).toBe(response.method);
      expect(decodeURIComponent(url.pathname)).toBe(response.path);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body = request.body ? parseRecordedJSON(Buffer.from(request.body).toString()) : undefined;
      let expected = response.requestBody;
      if (typeof expected === 'object' && expected !== null && 'customerTransactionId' in expected) {
        const actual = (body as { customerTransactionId: string }).customerTransactionId;
        expectStableKey(keys, String(expected.customerTransactionId), actual);
        expected = { ...expected, customerTransactionId: actual };
      }
      expect(body).toEqual(expected);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        const value = headers.get(header.toLowerCase());
        if (header.toLowerCase() === 'x-idempotence-uuid') expectStableKey(keys, values[0]!, String(value));
        else expect(value).toBe(values[0]);
      }
      expect(headers.get('idempotency-key')).toBeUndefined();
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'wise', name: ConnectionName });
  const listProfiles = new ListProfilesFlow(connection);
  const getProfile = new GetProfileFlow(connection);
  const getBalance = new GetBalanceFlow(connection);
  const createBalance = new CreateBalanceFlow(connection);
  const listBalances = new ListBalancesFlow(connection);
  const listAvailableBalanceCurrencies = new ListAvailableBalanceCurrenciesFlow(connection);
  const listPayinCurrencies = new ListPayinCurrenciesFlow(connection);
  const listRecipients = new ListRecipientsFlow(connection);
  const getExchangeRates = new GetExchangeRatesFlow(connection);
  const createQuote = new CreateQuoteFlow(connection);
  const getQuote = new GetQuoteFlow(connection);
  const createTransfer = new CreateTransferFlow(connection);
  const cancelTransfer = new CancelTransferFlow(connection);
  const registry = new Registry([
    listProfiles,
    getProfile,
    getBalance,
    createBalance,
    listBalances,
    listAvailableBalanceCurrencies,
    listPayinCurrencies,
    listRecipients,
    getExchangeRates,
    createQuote,
    getQuote,
    createTransfer,
    cancelTransfer
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-wise-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, listProfiles, ListProfilesInputSchema.parse, cases.get('listProfiles')!, pending);
    await verifyFlow(client, getProfile, GetProfileInputSchema.parse, cases.get('getProfile')!, pending);
    await verifyFlow(client, getBalance, GetBalanceInputSchema.parse, cases.get('getBalance')!, pending);
    await verifyFlow(client, createBalance, CreateBalanceInputSchema.parse, cases.get('createBalance')!, pending);
    await verifyFlow(client, listBalances, ListBalancesInputSchema.parse, cases.get('listBalances')!, pending);
    await verifyFlow(client, listAvailableBalanceCurrencies, ListPayinCurrenciesInputSchema.parse, cases.get('listAvailableBalanceCurrencies')!, pending);
    await verifyFlow(client, listPayinCurrencies, ListPayinCurrenciesInputSchema.parse, cases.get('listPayinCurrencies')!, pending);
    await verifyFlow(client, listRecipients, ListRecipientsInputSchema.parse, cases.get('listRecipients')!, pending);
    await verifyFlow(client, getExchangeRates, GetExchangeRatesInputSchema.parse, cases.get('getExchangeRates')!, pending);
    await verifyFlow(client, createQuote, CreateQuoteInputSchema.parse, cases.get('createQuote')!, pending);
    await verifyFlow(client, getQuote, GetQuoteInputSchema.parse, cases.get('getQuote')!, pending);
    await verifyFlow(client, createTransfer, CreateTransferInputSchema.parse, cases.get('createTransfer')!, pending);
    await verifyFlow(client, cancelTransfer, CancelTransferInputSchema.parse, cases.get('cancelTransfer')!, pending);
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
  const flowID = `wise-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput(jsonCodec<unknown>())).toEqual(scenario.expected.output);
  expect(pending).toHaveLength(0);
}

function expectStableKey(keys: Map<string, string>, recorded: string, actual: string): void {
  expect(actual).toMatch(/^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/);
  if (keys.has(recorded)) expect(actual).toBe(keys.get(recorded));
  keys.set(recorded, actual);
}

function parseRecordedJSON(value: string): unknown {
  const nativeJSON = JSON as typeof JSON & { rawJSON(value: string): unknown };
  return JSON.parse(value, (_key, field: unknown, context?: { source?: string }) =>
    typeof field === 'number' && !Number.isSafeInteger(field) && context?.source && /^-?[0-9]+$/.test(context.source)
      ? nativeJSON.rawJSON(context.source) : field) as unknown;
}
