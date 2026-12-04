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
import { SurveyMonkeyClient } from '../../src/client.js';
import { newConnection, GetSurveyInputSchema, CreateSurveyInputSchema, UpdateSurveyInputSchema, DeleteSurveyInputSchema, ListCollectorsInputSchema, GetCollectorInputSchema, CreateCollectorInputSchema, UpdateCollectorInputSchema, DeleteCollectorInputSchema, ListResponsesInputSchema, DeleteResponseInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/survey-inspection/flow.js';
import { GetSurveyFlow, CreateSurveyFlow, UpdateSurveyFlow, DeleteSurveyFlow, ListCollectorsFlow, GetCollectorFlow, CreateCollectorFlow, UpdateCollectorFlow, DeleteCollectorFlow, ListResponsesFlow, DeleteResponseFlow } from '../../examples/survey-inspection/operations.js';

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

it('runs SurveyMonkey resource Flows through a Dex Worker and retries creation', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/surveymonkey/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'getSurvey-success',
    'createSurvey-success',
    'updateSurvey-success',
    'deleteSurvey-success',
    'listCollectors-success',
    'getCollector-success',
    'createCollector-success',
    'updateCollector-success',
    'deleteCollector-success',
    'listResponses-success',
    'deleteResponse-success',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} /v3${exchange.path}`, exchange];
  }));
  const createTargets = new Set(['POST /v3/surveys', 'POST /v3/surveys/123456789/collectors']);
  const received: string[] = [];
  const provider = new SurveyMonkeyClient({ baseUrl: 'http://127.0.0.1:12345/v3' }, {
    resolve: async () => ({ accessToken: new SecretString('test-token') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${decodeURIComponent(url.pathname)}`;
      const response = replies.get(target);
      if (!response) throw new Error('no SurveyMonkey fixture for ' + url.pathname);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body: unknown = request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined;
      expect(body).toEqual(response.requestBody);
      expect(headers.get('idempotency-key')).toBeUndefined();
      received.push(target);
      if (createTargets.has(target) && received.filter(item => item === target).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'surveymonkey', name: ConnectionName });
  const getSurvey = new GetSurveyFlow(connection);
  const createSurvey = new CreateSurveyFlow(connection);
  const updateSurvey = new UpdateSurveyFlow(connection);
  const deleteSurvey = new DeleteSurveyFlow(connection);
  const listCollectors = new ListCollectorsFlow(connection);
  const getCollector = new GetCollectorFlow(connection);
  const createCollector = new CreateCollectorFlow(connection);
  const updateCollector = new UpdateCollectorFlow(connection);
  const deleteCollector = new DeleteCollectorFlow(connection);
  const listResponses = new ListResponsesFlow(connection);
  const deleteResponse = new DeleteResponseFlow(connection);
  const registry = new Registry([getSurvey, createSurvey, updateSurvey, deleteSurvey, listCollectors, getCollector, createCollector, updateCollector, deleteCollector, listResponses, deleteResponse]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-surveymonkey-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, getSurvey, GetSurveyInputSchema.parse, cases.get('getSurvey')!);
    await verifyFlow(client, createSurvey, CreateSurveyInputSchema.parse, cases.get('createSurvey')!);
    await verifyFlow(client, updateSurvey, UpdateSurveyInputSchema.parse, cases.get('updateSurvey')!);
    await verifyFlow(client, deleteSurvey, DeleteSurveyInputSchema.parse, cases.get('deleteSurvey')!);
    await verifyFlow(client, listCollectors, ListCollectorsInputSchema.parse, cases.get('listCollectors')!);
    await verifyFlow(client, getCollector, GetCollectorInputSchema.parse, cases.get('getCollector')!);
    await verifyFlow(client, createCollector, CreateCollectorInputSchema.parse, cases.get('createCollector')!);
    await verifyFlow(client, updateCollector, UpdateCollectorInputSchema.parse, cases.get('updateCollector')!);
    await verifyFlow(client, deleteCollector, DeleteCollectorInputSchema.parse, cases.get('deleteCollector')!);
    await verifyFlow(client, listResponses, ListResponsesInputSchema.parse, cases.get('listResponses')!);
    await verifyFlow(client, deleteResponse, DeleteResponseInputSchema.parse, cases.get('deleteResponse')!);
    expect(received.sort()).toEqual([...replies.keys(), ...createTargets].sort());
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario) {
  const flowID = `surveymonkey-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
