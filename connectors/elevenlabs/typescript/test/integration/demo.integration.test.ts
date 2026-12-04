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
import { ElevenLabsClient, newConnection, EditVoiceMetadataInputSchema, GetVoiceInputSchema, HistoryItemIdentityInputSchema, ListHistoryItemsInputSchema, ListModelsInputSchema, UpdateVoiceSettingsInputSchema, type ListVoicesOutput } from '../../src/index.js';
import { ConnectionName, ElevenLabsDemoFlow } from '../../examples/demo/flow.js';
import { ListModelsFlow, ListHistoryItemsFlow, GetHistoryItemFlow, DeleteHistoryItemFlow, GetVoiceFlow, EditVoiceMetadataFlow, DeleteVoiceFlow, UpdateVoiceSettingsFlow } from '../../examples/demo/operations.js';

it('lists voices through a real Dex Worker and fails an unwired provider rejection', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const requests: string[] = [];
  const server = createServer((request, response) => {
    requests.push(`${request.method} ${request.url}`);
    if (request.headers['xi-api-key'] !== 'test-key-123') { response.writeHead(401).end(); return; }
    if (request.url?.includes('reject')) { response.writeHead(403).end('private provider error'); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' });
    response.end(JSON.stringify({ voices: [{ voice_id: 'voice_meridian', name: 'Meridian Narrator' }], has_more: false }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-elevenlabs-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new ElevenLabsClient({ baseUrl: `http://127.0.0.1:${address.port}` }, {
    resolve: async () => ({ apiKey: new SecretString('test-key-123') }),
  });
  const flow = new ElevenLabsDemoFlow(newConnection(provider, { provider: 'elevenlabs', name: ConnectionName }));
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const successID = `elevenlabs-success-${randomUUID()}`;
    await client.startFlow(flow, successID, { pageSize: 10 });
    const success = await client.waitForFlow(successID, 60_000);
    expect(success.status, success.errorMessage).toBe('completed');
    expect(success.singleOutput<ListVoicesOutput>().voices?.[0]?.voiceId).toBe('voice_meridian');
    const rejectedID = `elevenlabs-rejected-${randomUUID()}`;
    await client.startFlow(flow, rejectedID, { nextPageToken: 'reject' });
    const rejected = await client.waitForFlow(rejectedID, 60_000);
    expect(rejected.status).toBe('failed');
    expect(rejected.errorMessage).toContain('providerRejected');
    expect(requests).toHaveLength(2);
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

it('runs all ElevenLabs operation Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../conformance/connectors/elevenlabs/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames: Record<string, string> = {"listModels": "listModels-listed", "listHistoryItems": "listHistoryItems-success", "getHistoryItem": "getHistoryItem-success", "deleteHistoryItem": "deleteHistoryItem-success", "getVoice": "getVoice-found", "editVoiceMetadata": "editVoiceMetadata-success", "deleteVoice": "deleteVoice-success", "updateVoiceSettings": "updateVoiceSettings-updated"};
  const cases = new Map(scenarios.filter(scenario =>
    scenario.name === sampleNames[scenario.operation],
  ).map(scenario => [
    'ElevenLabs' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  const received: string[] = [];
  const retryTarget = 'POST /v1/voices/voice_meridian/settings/edit';
  const provider = new ElevenLabsClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ apiKey: new SecretString('test-key-123') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${url.pathname}`;
      const response = replies.get(target);
      if (!response) throw new Error('no Go fixture for ' + url.pathname);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        if (values[0] === 'multipart/form-data') {
          expect(headers.get(header.toLowerCase())).toMatch(/^multipart\/form-data; boundary=/u);
        } else {
          expect(headers.get(header.toLowerCase())).toBe(values[0]);
        }
      }
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const expected = response.requestBody as { $multipart?: { headers: Record<string, string[]>; bodyBase64: string }[] } | undefined;
      if (expected?.$multipart) {
        const contentType = headers.get('content-type');
        if (!request.body || typeof contentType !== 'string') throw new Error('multipart body missing');
        const form = await new Response(new Uint8Array(request.body), { headers: { 'Content-Type': contentType } }).formData();
        const parts: [string, FormDataEntryValue][] = [];
        form.forEach((value, name) => parts.push([name, value]));
        expect(parts).toEqual(expected.$multipart.map(part => [
          /name="([^"]+)"/u.exec(part.headers['Content-Disposition']?.[0] ?? '')?.[1],
          Buffer.from(part.bodyBase64, 'base64').toString(),
        ]));
      } else {
        const body: unknown = request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined;
        expect(body).toEqual(expected);
      }
      received.push(target);
      if (target === retryTarget && received.filter(item => item === target).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'elevenlabs', name: ConnectionName });
  const listModels = new ListModelsFlow(connection);
  const listHistoryItems = new ListHistoryItemsFlow(connection);
  const getHistoryItem = new GetHistoryItemFlow(connection);
  const deleteHistoryItem = new DeleteHistoryItemFlow(connection);
  const getVoice = new GetVoiceFlow(connection);
  const editVoiceMetadata = new EditVoiceMetadataFlow(connection);
  const deleteVoice = new DeleteVoiceFlow(connection);
  const updateVoiceSettings = new UpdateVoiceSettingsFlow(connection);
  const registry = new Registry([
    listModels,
    listHistoryItems,
    getHistoryItem,
    deleteHistoryItem,
    getVoice,
    editVoiceMetadata,
    deleteVoice,
    updateVoiceSettings,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-elevenlabs-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, listModels, ListModelsInputSchema.parse, cases);
    await verifyResourceFlow(client, listHistoryItems, ListHistoryItemsInputSchema.parse, cases);
    await verifyResourceFlow(client, getHistoryItem, HistoryItemIdentityInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteHistoryItem, HistoryItemIdentityInputSchema.parse, cases);
    await verifyResourceFlow(client, getVoice, GetVoiceInputSchema.parse, cases);
    await verifyResourceFlow(client, editVoiceMetadata, EditVoiceMetadataInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteVoice, GetVoiceInputSchema.parse, cases);
    await verifyResourceFlow(client, updateVoiceSettings, UpdateVoiceSettingsInputSchema.parse, cases);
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
  const flowId = 'elevenlabs-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
