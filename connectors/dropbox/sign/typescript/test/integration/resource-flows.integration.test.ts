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
import { DropboxSignClient } from '../../src/client.js';
import {
  newConnection,
  GetSignatureRequestInputSchema,
  ListSignatureRequestsInputSchema,
  ListTemplatesInputSchema,
  RemindSignatureRequestInputSchema,
  SendSignatureRequestInputSchema,
  SendSignatureRequestWithTemplateInputSchema,
  TemplateIdentityInputSchema,
  UpdateSignerNameInputSchema,
} from '../../src/index.js';
import { ConnectionName } from '../../examples/signature-request-inspection/flow.js';
import {
  ListSignatureRequestsFlow,
  SendSignatureRequestFlow,
  SendSignatureRequestWithTemplateFlow,
  CancelIncompleteSignatureRequestFlow,
  RemindSignatureRequestFlow,
  UpdateSignerNameFlow,
  ListTemplatesFlow,
  GetTemplateFlow,
  DeleteTemplateFlow,
} from '../../examples/signature-request-inspection/operations.js';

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

it('runs Dropbox Sign resource Flows through a Dex Worker and retries a send', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../../conformance/connectors/dropbox/sign/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'listSignatureRequests-success',
    'sendSignatureRequest-success',
    'sendSignatureRequestWithTemplate-success',
    'cancelIncompleteSignatureRequest-success',
    'remindSignatureRequest-success',
    'updateSignerName-success',
    'listTemplates-success',
    'getTemplate-success',
    'deleteTemplate-success',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  const sendTarget = 'POST /signature_request/send';
  const received: string[] = [];
  const provider = new DropboxSignClient({ baseUrl: 'http://127.0.0.1:12345/v3' }, {
    resolve: async () => ({ apiKey: new SecretString('sample-dropbox-sign-api-key') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${decodeURIComponent(url.pathname).replace(/^\/v3/, '')}`;
      const response = replies.get(target);
      if (!response) throw new Error('no Dropbox Sign fixture for ' + url.pathname);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      const contentType = headers.get('content-type');
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        if (values[0] === 'multipart/form-data') expect(contentType).toMatch(/^multipart\/form-data; boundary=/);
        else expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      if (contentType?.startsWith('multipart/form-data;')) {
        const form = await new Response(new Uint8Array(request.body ?? []), {
          headers: { 'Content-Type': contentType },
        }).formData();
        const update = UpdateSignerNameInputSchema.parse(cases.get('updateSignerName')!.input);
        expect([...form.entries()]).toEqual([['signature_id', update.signatureId], ['name', update.name]]);
      } else {
        const body: unknown = request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined;
        expect(body).toEqual(response.requestBody);
      }
      received.push(target);
      if (target === sendTarget && received.filter(item => item === target).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'dropbox-sign', name: ConnectionName });
  const listSignatureRequests = new ListSignatureRequestsFlow(connection);
  const sendSignatureRequest = new SendSignatureRequestFlow(connection);
  const sendSignatureRequestWithTemplate = new SendSignatureRequestWithTemplateFlow(connection);
  const cancelIncompleteSignatureRequest = new CancelIncompleteSignatureRequestFlow(connection);
  const remindSignatureRequest = new RemindSignatureRequestFlow(connection);
  const updateSignerName = new UpdateSignerNameFlow(connection);
  const listTemplates = new ListTemplatesFlow(connection);
  const getTemplate = new GetTemplateFlow(connection);
  const deleteTemplate = new DeleteTemplateFlow(connection);
  const registry = new Registry([
    listSignatureRequests,
    sendSignatureRequest,
    sendSignatureRequestWithTemplate,
    cancelIncompleteSignatureRequest,
    remindSignatureRequest,
    updateSignerName,
    listTemplates,
    getTemplate,
    deleteTemplate,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-dropbox-sign-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, listSignatureRequests, ListSignatureRequestsInputSchema.parse, cases.get('listSignatureRequests')!);
    await verifyFlow(client, sendSignatureRequest, SendSignatureRequestInputSchema.parse, cases.get('sendSignatureRequest')!);
    await verifyFlow(client, sendSignatureRequestWithTemplate, SendSignatureRequestWithTemplateInputSchema.parse, cases.get('sendSignatureRequestWithTemplate')!);
    await verifyFlow(client, cancelIncompleteSignatureRequest, GetSignatureRequestInputSchema.parse, cases.get('cancelIncompleteSignatureRequest')!);
    await verifyFlow(client, remindSignatureRequest, RemindSignatureRequestInputSchema.parse, cases.get('remindSignatureRequest')!);
    await verifyFlow(client, updateSignerName, UpdateSignerNameInputSchema.parse, cases.get('updateSignerName')!);
    await verifyFlow(client, listTemplates, ListTemplatesInputSchema.parse, cases.get('listTemplates')!);
    await verifyFlow(client, getTemplate, TemplateIdentityInputSchema.parse, cases.get('getTemplate')!);
    await verifyFlow(client, deleteTemplate, TemplateIdentityInputSchema.parse, cases.get('deleteTemplate')!);
    expect(received.sort()).toEqual([...replies.keys(), sendTarget].sort());
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario) {
  const flowID = `dropbox-sign-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
