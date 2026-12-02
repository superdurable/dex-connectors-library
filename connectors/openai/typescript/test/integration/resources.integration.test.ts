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
import { OpenAIClient } from '../../src/client.js';
import { newConnection, ConversationIDRequestSchema, CreateConversationRequestSchema, DeleteResponseRequestSchema, FileIDRequestSchema, ListFilesRequestSchema, UpdateConversationRequestSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/summarize-text/workflow.js';
import { DeleteResponseFlow, CreateConversationFlow, RetrieveConversationFlow, UpdateConversationFlow, DeleteConversationFlow, ListFilesFlow, DeleteFileFlow } from '../../examples/summarize-text/operations.js';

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

it('runs all OpenAI operation Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../conformance/connectors/openai/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames: Record<string, string> = {"deleteResponse": "delete-deleted", "createConversation": "createConversation-success", "retrieveConversation": "retrieveConversation-success", "updateConversation": "updateConversation-success", "deleteConversation": "deleteConversation-success", "listFiles": "listFiles-success", "deleteFile": "deleteFile-success"};
  const cases = new Map(scenarios.filter(scenario =>
    scenario.name === sampleNames[scenario.operation],
  ).map(scenario => [
    'OpenAI' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  const received: string[] = [];
  const retryTarget = 'POST /conversations';
  const provider = new OpenAIClient({ endpoint: 'http://127.0.0.1:12345/v1' }, {
    resolve: async () => ({ apiKey: new SecretString('test-secret-key') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${url.pathname.replace(/^\/v1/, '')}`;
      const response = replies.get(target);
      if (!response) throw new Error('no Go fixture for ' + url.pathname);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) expect(headers.get(header.toLowerCase())).toBe(values[0]);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body: unknown = request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined;
      expect(body).toEqual(response.requestBody);
      received.push(target);
      if (target === retryTarget && received.filter(item => item === target).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'openai', name: ConnectionName });
  const deleteResponse = new DeleteResponseFlow(connection);
  const createConversation = new CreateConversationFlow(connection);
  const retrieveConversation = new RetrieveConversationFlow(connection);
  const updateConversation = new UpdateConversationFlow(connection);
  const deleteConversation = new DeleteConversationFlow(connection);
  const listFiles = new ListFilesFlow(connection);
  const deleteFile = new DeleteFileFlow(connection);
  const registry = new Registry([
    deleteResponse,
    createConversation,
    retrieveConversation,
    updateConversation,
    deleteConversation,
    listFiles,
    deleteFile,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-openai-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, deleteResponse, DeleteResponseRequestSchema.parse, cases);
    await verifyResourceFlow(client, createConversation, CreateConversationRequestSchema.parse, cases);
    await verifyResourceFlow(client, retrieveConversation, ConversationIDRequestSchema.parse, cases);
    await verifyResourceFlow(client, updateConversation, UpdateConversationRequestSchema.parse, cases);
    await verifyResourceFlow(client, deleteConversation, ConversationIDRequestSchema.parse, cases);
    await verifyResourceFlow(client, listFiles, ListFilesRequestSchema.parse, cases);
    await verifyResourceFlow(client, deleteFile, FileIDRequestSchema.parse, cases);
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
  const flowId = 'openai-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
