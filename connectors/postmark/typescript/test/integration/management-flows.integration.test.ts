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
import { PostmarkClient } from '../../src/client.js';
import { exactIntegerJSONCodec, parseExactIntegerJSON, newConnection, ActivateBounceInputSchema, CreateSuppressionInputSchema, CreateTemplateInputSchema, DeleteSuppressionInputSchema, DeleteTemplateInputSchema, GetBounceInputSchema, GetInboundMessageDetailsInputSchema, GetTemplateInputSchema, InboundMessageActionInputSchema, ListBouncesInputSchema, ListInboundMessagesInputSchema, ListSuppressionsInputSchema, ListTemplatesInputSchema, SendEmailInputSchema, SendEmailWithTemplateInputSchema, UpdateTemplateInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/outbound-lookup/flow.js';
import { SendEmailFlow, ListTemplatesFlow, GetTemplateFlow, CreateTemplateFlow, UpdateTemplateFlow, DeleteTemplateFlow, ListBouncesFlow, GetBounceFlow, ActivateBounceFlow, ListSuppressionsFlow, CreateSuppressionFlow, DeleteSuppressionFlow, SendEmailWithTemplateFlow, ListInboundMessagesFlow, GetInboundMessageDetailsFlow, BypassInboundMessageFlow, RetryInboundMessageFlow } from '../../examples/outbound-lookup/operations.js';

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

it('runs Postmark Flows and confirms ambiguous writes before repeating', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/postmark/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'sendEmail-confirm-after-unknown',
    'listTemplates-success',
    'getTemplate-success',
    'createTemplate-confirm-after-unknown',
    'updateTemplate-success',
    'deleteTemplate-success',
    'listBounces-success',
    'getBounce-exact-provider-id',
    'activateBounce-success',
    'listSuppressions-success',
    'createSuppression-success',
    'deleteSuppression-success',
    'sendEmailWithTemplate-confirm-after-unknown',
    'listInboundMessages-success',
    'getInboundMessageDetails-success',
    'bypassInboundMessage-confirm-after-unknown',
    'retryInboundMessage-confirm-after-unknown',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const pending: ResourceScenario['exchanges'] = [];
  const markers = new Map<string, string>();
  const provider = new PostmarkClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ apiKey: new SecretString('test-secret-token') }),
  }, {
    send: async request => {
      const response = pending.shift();
      if (!response) throw new TypeError('no Postmark fixture for this request');
      const url = new URL(request.url);
      expect(request.method).toBe(response.method);
      const body = request.body?.length ? parseExactIntegerJSON(Buffer.from(request.body).toString()) : undefined;
      const expected = response.requestBody as { Metadata?: { dex_call_id: string }; Alias?: string } | undefined;
      const actual = body as typeof expected;
      if (expected?.Metadata) {
        const marker = actual?.Metadata?.dex_call_id ?? '';
        expectStableMarker(markers, expected.Metadata.dex_call_id, marker);
      }
      if (expected?.Alias?.startsWith('dex-')) {
        const marker = actual?.Alias ?? '';
        expect(marker.startsWith('dex-')).toBe(true);
        expectStableMarker(markers, expected.Alias, marker.slice(4), 'dex-');
      }
      expect(decodeURIComponent(url.pathname)).toBe(applyMarkers(response.path, markers));
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) =>
        values.map(value => [key, applyMarkers(value, markers)]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      expect(body).toEqual(expected === undefined ? undefined :
        parseExactIntegerJSON(applyMarkers(JSON.stringify(expected), markers)));
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      expect(headers.get('idempotency-key')).toBeUndefined();
      return { status: response.status, headers: response.headers, body: Buffer.from(applyMarkers(response.body, markers)) };
    },
  });
  const connection = newConnection(provider, { provider: 'postmark', name: ConnectionName });
  const sendEmail = new SendEmailFlow(connection);
  const listTemplates = new ListTemplatesFlow(connection);
  const getTemplate = new GetTemplateFlow(connection);
  const createTemplate = new CreateTemplateFlow(connection);
  const updateTemplate = new UpdateTemplateFlow(connection);
  const deleteTemplate = new DeleteTemplateFlow(connection);
  const listBounces = new ListBouncesFlow(connection);
  const getBounce = new GetBounceFlow(connection);
  const activateBounce = new ActivateBounceFlow(connection);
  const listSuppressions = new ListSuppressionsFlow(connection);
  const createSuppression = new CreateSuppressionFlow(connection);
  const deleteSuppression = new DeleteSuppressionFlow(connection);
  const sendEmailWithTemplate = new SendEmailWithTemplateFlow(connection);
  const listInboundMessages = new ListInboundMessagesFlow(connection);
  const getInboundMessageDetails = new GetInboundMessageDetailsFlow(connection);
  const bypassInboundMessage = new BypassInboundMessageFlow(connection);
  const retryInboundMessage = new RetryInboundMessageFlow(connection);
  const registry = new Registry([
    sendEmail,
    listTemplates,
    getTemplate,
    createTemplate,
    updateTemplate,
    deleteTemplate,
    listBounces,
    getBounce,
    activateBounce,
    listSuppressions,
    createSuppression,
    deleteSuppression,
    sendEmailWithTemplate,
    listInboundMessages,
    getInboundMessageDetails,
    bypassInboundMessage,
    retryInboundMessage
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-postmark-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, sendEmail, SendEmailInputSchema.parse, cases.get('sendEmail')!, pending, markers);
    await verifyFlow(client, listTemplates, ListTemplatesInputSchema.parse, cases.get('listTemplates')!, pending, markers);
    await verifyFlow(client, getTemplate, GetTemplateInputSchema.parse, cases.get('getTemplate')!, pending, markers);
    await verifyFlow(client, createTemplate, CreateTemplateInputSchema.parse, cases.get('createTemplate')!, pending, markers);
    await verifyFlow(client, updateTemplate, UpdateTemplateInputSchema.parse, cases.get('updateTemplate')!, pending, markers);
    await verifyFlow(client, deleteTemplate, DeleteTemplateInputSchema.parse, cases.get('deleteTemplate')!, pending, markers);
    await verifyFlow(client, listBounces, ListBouncesInputSchema.parse, cases.get('listBounces')!, pending, markers);
    await verifyFlow(client, getBounce, GetBounceInputSchema.parse, cases.get('getBounce')!, pending, markers);
    await verifyFlow(client, activateBounce, ActivateBounceInputSchema.parse, cases.get('activateBounce')!, pending, markers);
    await verifyFlow(client, listSuppressions, ListSuppressionsInputSchema.parse, cases.get('listSuppressions')!, pending, markers);
    await verifyFlow(client, createSuppression, CreateSuppressionInputSchema.parse, cases.get('createSuppression')!, pending, markers);
    await verifyFlow(client, deleteSuppression, DeleteSuppressionInputSchema.parse, cases.get('deleteSuppression')!, pending, markers);
    await verifyFlow(client, sendEmailWithTemplate, SendEmailWithTemplateInputSchema.parse, cases.get('sendEmailWithTemplate')!, pending, markers);
    await verifyFlow(client, listInboundMessages, ListInboundMessagesInputSchema.parse, cases.get('listInboundMessages')!, pending, markers);
    await verifyFlow(client, getInboundMessageDetails, GetInboundMessageDetailsInputSchema.parse, cases.get('getInboundMessageDetails')!, pending, markers);
    await verifyFlow(client, bypassInboundMessage, InboundMessageActionInputSchema.parse, cases.get('bypassInboundMessage')!, pending, markers);
    await verifyFlow(client, retryInboundMessage, InboundMessageActionInputSchema.parse, cases.get('retryInboundMessage')!, pending, markers);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario,
  pending: ResourceScenario['exchanges'], markers: ReadonlyMap<string, string>) {
  pending.push(...scenario.exchanges);
  const flowID = `postmark-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput(exactIntegerJSONCodec<unknown>())).toEqual(
    parseExactIntegerJSON(applyMarkers(JSON.stringify(scenario.expected.output), markers)));
  expect(pending).toHaveLength(0);
}

function applyMarkers(text: string, markers: ReadonlyMap<string, string>): string {
  for (const [recorded, actual] of markers) text = text.replaceAll(recorded, actual);
  return text;
}

function expectStableMarker(markers: Map<string, string>, recorded: string, value: string, prefix = ''): void {
  expect(value).toMatch(/^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/);
  if (markers.has(recorded)) expect(prefix + value).toBe(markers.get(recorded));
  markers.set(recorded, prefix + value);
}
