// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import * as ses from '../../src/index.js';
import { ConnectionName } from '../../examples/identity-lookup/flow.js';
import * as flows from '../../examples/identity-lookup/operations.js';

interface Exchange {
  method: string;
  path: string;
  query?: Record<string, string[]>;
  requestHeaders: Record<string, string[]>;
  requestBody?: unknown;
  status: number;
  headers: Record<string, string>;
  body: string;
}
interface Scenario {
  name: string;
  input: unknown;
  expected: { output: unknown };
  exchanges: Exchange[];
}

it('runs SES operations, retries a 503, and stops after the send cap', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../../conformance/connectors/amazon/ses/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: Scenario[] };
  const byName = new Map(scenarios.map(scenario => [scenario.name, scenario]));
  const pending: Exchange[] = [];
  const provider = new ses.AmazonSESClient({
    endpoint: 'http://127.0.0.1:12345', region: 'eu-west-1',
  }, {
    resolve: async () => ({
      accessKeyId: new SecretString('AKIASESCONNECTOR'),
      secretAccessKey: new SecretString('ses-test-secret'),
      sessionToken: new SecretString(''),
    }),
  }, {
    now: () => new Date('2026-10-30T00:00:00Z'),
    send: async request => {
      const exchange = pending.shift();
      if (!exchange) throw new Error('unexpected SES request');
      const url = new URL(request.url);
      expect(request.method).toBe(exchange.method);
      expect(decodeURIComponent(url.pathname)).toBe(exchange.path);
      const query = Object.entries(exchange.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      expect(request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined).toEqual(exchange.requestBody);
      const actualHeaders = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [name, expected] of Object.entries(exchange.requestHeaders))
        expect(actualHeaders.get(name.toLowerCase())).toBe(expected[0]);
      const headers = Object.fromEntries(Object.entries(exchange.headers).map(([name, value]) =>
        [name.toLowerCase(), value]));
      return { status: exchange.status, headers, body: Buffer.from(exchange.body) };
    },
  });
  const connection = ses.newConnection(provider, { provider: 'amazon-ses', name: ConnectionName });
  const createEmailIdentity = new flows.CreateEmailIdentityFlow(connection);
  const listEmailIdentities = new flows.ListEmailIdentitiesFlow(connection);
  const deleteEmailIdentity = new flows.DeleteEmailIdentityFlow(connection);
  const sendEmail = new flows.SendEmailFlow(connection);
  const createEmailTemplate = new flows.CreateEmailTemplateFlow(connection);
  const getEmailTemplate = new flows.GetEmailTemplateFlow(connection);
  const listEmailTemplates = new flows.ListEmailTemplatesFlow(connection);
  const updateEmailTemplate = new flows.UpdateEmailTemplateFlow(connection);
  const deleteEmailTemplate = new flows.DeleteEmailTemplateFlow(connection);
  const sendTemplatedEmail = new flows.SendTemplatedEmailFlow(connection);
  const createCustomVerificationEmailTemplate = new flows.CreateCustomVerificationEmailTemplateFlow(connection);
  const getCustomVerificationEmailTemplate = new flows.GetCustomVerificationEmailTemplateFlow(connection);
  const listCustomVerificationEmailTemplates = new flows.ListCustomVerificationEmailTemplatesFlow(connection);
  const updateCustomVerificationEmailTemplate = new flows.UpdateCustomVerificationEmailTemplateFlow(connection);
  const deleteCustomVerificationEmailTemplate = new flows.DeleteCustomVerificationEmailTemplateFlow(connection);
  const sendCustomVerificationEmail = new flows.SendCustomVerificationEmailFlow(connection);
  const registry = new Registry([
    createEmailIdentity,
    listEmailIdentities,
    deleteEmailIdentity,
    sendEmail,
    createEmailTemplate,
    getEmailTemplate,
    listEmailTemplates,
    updateEmailTemplate,
    deleteEmailTemplate,
    sendTemplatedEmail,
    createCustomVerificationEmailTemplate,
    getCustomVerificationEmailTemplate,
    listCustomVerificationEmailTemplates,
    updateCustomVerificationEmailTemplate,
    deleteCustomVerificationEmailTemplate,
    sendCustomVerificationEmail,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-ses-management-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(client, createEmailIdentity, ses.CreateEmailIdentityInputSchema.parse, byName.get('createIdentity-created')!, pending);
    await verify(client, listEmailIdentities, ses.ListEmailIdentitiesInputSchema.parse, byName.get('list-page')!, pending);
    await verify(client, deleteEmailIdentity, ses.DeleteEmailIdentityInputSchema.parse, byName.get('delete-deleted')!, pending);
    await verify(client, sendEmail, ses.SendEmailInputSchema.parse, byName.get('send-503-then-acknowledged')!, pending);
    await verify(client, createEmailTemplate, ses.CreateEmailTemplateInputSchema.parse, byName.get('template-create-created')!, pending);
    await verify(client, getEmailTemplate, ses.GetEmailTemplateInputSchema.parse, byName.get('template-get-found')!, pending);
    await verify(client, listEmailTemplates, ses.ListEmailTemplatesInputSchema.parse, byName.get('template-list-opaque-query')!, pending);
    await verify(client, updateEmailTemplate, ses.UpdateEmailTemplateInputSchema.parse, byName.get('template-update-updated')!, pending);
    await verify(client, deleteEmailTemplate, ses.DeleteEmailTemplateInputSchema.parse, byName.get('template-delete-deleted')!, pending);
    await verify(client, sendTemplatedEmail, ses.SendTemplatedEmailInputSchema.parse, byName.get('template-send-sent')!, pending);
    await verify(client, createCustomVerificationEmailTemplate, ses.CreateCustomVerificationEmailTemplateInputSchema.parse, byName.get('custom-create-created')!, pending);
    await verify(client, getCustomVerificationEmailTemplate, ses.GetCustomVerificationEmailTemplateInputSchema.parse, byName.get('custom-get-found')!, pending);
    await verify(client, listCustomVerificationEmailTemplates, ses.ListCustomVerificationEmailTemplatesInputSchema.parse, byName.get('custom-list-page')!, pending);
    await verify(client, updateCustomVerificationEmailTemplate, ses.UpdateCustomVerificationEmailTemplateInputSchema.parse, byName.get('custom-update-updated')!, pending);
    await verify(client, deleteCustomVerificationEmailTemplate, ses.DeleteCustomVerificationEmailTemplateInputSchema.parse, byName.get('custom-delete-deleted')!, pending);
    await verify(client, sendCustomVerificationEmail, ses.SendCustomVerificationEmailInputSchema.parse, byName.get('custom-send-sent')!, pending);
    const ambiguous = byName.get('send-ambiguous-three-dispatches')!;
    pending.push(...ambiguous.exchanges);
    const id = `ses-send-cap-${randomUUID()}`;
    await client.startFlow(sendEmail, id, ses.SendEmailInputSchema.parse(ambiguous.input));
    const outcome = await client.waitForFlow(id, 30_000);
    expect(outcome.status).toBe('failed');
    expect(outcome.errorMessage).toMatch(/uncertain/i);
    expect(pending).toHaveLength(0);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verify<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input,
  scenario: Scenario, pending: Exchange[]): Promise<void> {
  pending.push(...scenario.exchanges);
  const id = `ses-typescript-${scenario.name}-${randomUUID()}`;
  await client.startFlow(flow, id, parse(scenario.input));
  const result = await client.waitForFlow(id, 30_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
  expect(pending).toHaveLength(0);
}
