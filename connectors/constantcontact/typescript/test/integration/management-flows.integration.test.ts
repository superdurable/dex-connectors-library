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
import * as cc from '../../src/index.js';
import { ConnectionName } from '../../examples/contact-inspection/flow.js';
import * as flows from '../../examples/contact-inspection/operations.js';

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

it('runs Constant Contact operations through Dex and limits contact creation dispatches', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../conformance/connectors/constantcontact/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: Scenario[] };
  const byName = new Map(scenarios.map(scenario => [scenario.name, scenario]));
  const pending: Exchange[] = [];
  const provider = new cc.ConstantContactClient({ baseUrl: 'http://127.0.0.1:12345/v3' }, {
    resolve: async () => ({
      oauthClientId: 'app-id', oauthClientSecret: new SecretString('app-secret'),
      accessToken: new SecretString('sample-access-token'), refreshToken: new SecretString('sample-refresh-token'),
    }),
  }, {
    send: async request => {
      const exchange = pending.shift();
      if (!exchange) throw new Error('unexpected Constant Contact request');
      const url = new URL(request.url);
      expect(request.method).toBe(exchange.method);
      expect(decodeURIComponent(url.pathname)).toBe("/v3" + exchange.path);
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
  const connection = cc.newConnection(provider, { provider: 'constantcontact', name: ConnectionName });
  const getSegment = new flows.GetSegmentFlow(connection);
  const listSegments = new flows.ListSegmentsFlow(connection);
  const createSegment = new flows.CreateSegmentFlow(connection);
  const updateSegment = new flows.UpdateSegmentFlow(connection);
  const deleteSegment = new flows.DeleteSegmentFlow(connection);
  const getActivity = new flows.GetActivityFlow(connection);
  const listActivities = new flows.ListActivitiesFlow(connection);
  const createContact = new flows.CreateContactFlow(connection);
  const listContacts = new flows.ListContactsFlow(connection);
  const updateContact = new flows.UpdateContactFlow(connection);
  const deleteContact = new flows.DeleteContactFlow(connection);
  const getContactList = new flows.GetContactListFlow(connection);
  const listContactLists = new flows.ListContactListsFlow(connection);
  const createContactList = new flows.CreateContactListFlow(connection);
  const updateContactList = new flows.UpdateContactListFlow(connection);
  const deleteContactList = new flows.DeleteContactListFlow(connection);
  const registry = new Registry([
    getSegment,
    listSegments,
    createSegment,
    updateSegment,
    deleteSegment,
    getActivity,
    listActivities,
    createContact,
    listContacts,
    updateContact,
    deleteContact,
    getContactList,
    listContactLists,
    createContactList,
    updateContactList,
    deleteContactList,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-cc-management-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(client, getSegment, cc.GetSegmentInputSchema.parse, byName.get('getSegment-success')!, pending);
    await verify(client, listSegments, cc.ListSegmentsInputSchema.parse, byName.get('listSegments-success')!, pending);
    await verify(client, createSegment, cc.CreateSegmentInputSchema.parse, byName.get('createSegment-success')!, pending);
    await verify(client, updateSegment, cc.UpdateSegmentInputSchema.parse, byName.get('updateSegment-success')!, pending);
    await verify(client, deleteSegment, cc.DeleteSegmentInputSchema.parse, byName.get('deleteSegment-success')!, pending);
    await verify(client, getActivity, cc.GetActivityInputSchema.parse, byName.get('getActivity-success')!, pending);
    await verify(client, listActivities, cc.ListActivitiesInputSchema.parse, byName.get('listActivities-success')!, pending);
    await verify(client, createContact, cc.CreateContactInputSchema.parse, byName.get('createContact-success')!, pending);
    await verify(client, listContacts, cc.ListContactsInputSchema.parse, byName.get('listContacts-success')!, pending);
    await verify(client, updateContact, cc.UpdateContactInputSchema.parse, byName.get('updateContact-success')!, pending);
    await verify(client, deleteContact, cc.DeleteContactInputSchema.parse, byName.get('deleteContact-success')!, pending);
    await verify(client, getContactList, cc.GetContactListInputSchema.parse, byName.get('getContactList-success')!, pending);
    await verify(client, listContactLists, cc.ListContactListsInputSchema.parse, byName.get('listContactLists-success')!, pending);
    await verify(client, createContactList, cc.CreateContactListInputSchema.parse, byName.get('createContactList-success')!, pending);
    await verify(client, updateContactList, cc.UpdateContactListInputSchema.parse, byName.get('updateContactList-success')!, pending);
    await verify(client, deleteContactList, cc.DeleteContactListInputSchema.parse, byName.get('deleteContactList-success')!, pending);
    const segment = byName.get('getSegment-success')!;
    const segmentId = '9223372036854775807';
    const segmentInput = cc.parseExactIntegerJSON(`{"segmentId":${segmentId}}`);
    const segmentOutput = cc.parseExactIntegerJSON(JSON.stringify(segment.expected.output)
      .replace('"segmentId":30', `"segmentId":${segmentId}`));
    await verify(client, getSegment, cc.GetSegmentInputSchema.parse, {
      name: 'getSegment-exact-int64',
      input: segmentInput,
      expected: { output: segmentOutput },
      exchanges: segment.exchanges.map(exchange => ({
        ...exchange,
        path: '/segments/' + segmentId,
        body: exchange.body.replace('"segment_id":30', `"segment_id":${segmentId}`),
      })),
    }, pending);

    const success = byName.get('createContact-success')!;
    const retry = byName.get('createContact-serviceUnavailable')!;
    await verify(client, createContact, cc.CreateContactInputSchema.parse, {
      ...success, exchanges: [...retry.exchanges, ...success.exchanges],
    }, pending);

    const failure = byName.get('createContact-serverFailure')!.exchanges[0]!;
    const lookup = byName.get('createContact-readBackThenResend')!.exchanges[0]!;
    pending.push(failure, lookup, failure, lookup, failure, lookup);
    const id = `cc-create-send-cap-${randomUUID()}`;
    await client.startFlow(createContact, id, cc.CreateContactInputSchema.parse(success.input));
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
  const id = `cc-typescript-${scenario.name}-${randomUUID()}`;
  await client.startFlow(flow, id, parse(scenario.input));
  const result = await client.waitForFlow(id, 30_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput(cc.exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
  expect(pending).toHaveLength(0);
}
