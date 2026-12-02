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
import { CampaignMonitorClient } from '../../src/client.js';
import { exactIntegerJSONCodec, parseExactIntegerJSON, newConnection, CreateDraftCampaignInputSchema, CreateListInputSchema, CreateSegmentInputSchema, DeleteCampaignInputSchema, DeleteListInputSchema, DeleteSegmentInputSchema, DeleteSubscriberInputSchema, GetCampaignSummaryInputSchema, GetListInputSchema, GetSegmentInputSchema, GetSubscriberInputSchema, ListCampaignsInputSchema, ListSegmentsInputSchema, ListSubscriberListsInputSchema, ListSubscribersInputSchema, SendCampaignInputSchema, SendCampaignPreviewInputSchema, UnscheduleCampaignInputSchema, UnsubscribeSubscriberInputSchema, UpdateListInputSchema, UpdateSegmentInputSchema, UpdateSubscriberInputSchema, UpsertSubscriberInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/client-discovery/flow.js';
import { ListCampaignsFlow, GetCampaignSummaryFlow, CreateDraftCampaignFlow, SendCampaignFlow, SendCampaignPreviewFlow, UnscheduleCampaignFlow, DeleteCampaignFlow, ListSegmentsFlow, GetSegmentFlow, CreateSegmentFlow, UpdateSegmentFlow, DeleteSegmentFlow, GetListFlow, CreateListFlow, UpdateListFlow, DeleteListFlow, ListSubscribersFlow, ListSubscriberListsFlow, GetSubscriberFlow, UpsertSubscriberFlow, UpdateSubscriberFlow, DeleteSubscriberFlow, UnsubscribeSubscriberFlow } from '../../examples/client-discovery/operations.js';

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

it('runs Campaign Monitor Flows and verifies read-back after unknown campaign writes', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/campaignmonitor/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'listCampaigns-sent',
    'getCampaignSummary-success',
    'createDraftCampaign-confirm-unknown-write',
    'sendCampaign-confirm-unknown-write',
    'sendCampaignPreview-acknowledged',
    'unscheduleCampaign-acknowledged',
    'deleteCampaign-acknowledged',
    'listSegments-success',
    'getSegment-success',
    'createSegment-success',
    'updateSegment-clear-rules',
    'deleteSegment-acknowledged',
    'getList-success',
    'createList-success',
    'updateList-acknowledged',
    'deleteList-acknowledged',
    'listSubscribers-exact-page-integers',
    'listSubscriberLists-success',
    'getSubscriber-success',
    'upsertSubscriber-success',
    'updateSubscriber-success',
    'deleteSubscriber-success',
    'unsubscribeSubscriber-alreadyUnsubscribed',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const pending: ResourceScenario['exchanges'] = [];
  const provider = new CampaignMonitorClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ apiKey: new SecretString('test-token') }),
  }, {
    send: async request => {
      const response = pending.shift();
      if (!response) throw new TypeError('no CampaignMonitor fixture for this request');
      const url = new URL(request.url);
      expect(request.method).toBe(response.method);
      expect(decodeURIComponent(url.pathname)).toBe(response.path);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body = request.body ? parseExactIntegerJSON(Buffer.from(request.body).toString()) : undefined;
      expect(body).toEqual(response.requestBody);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      expect(headers.get('idempotency-key')).toBeUndefined();
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'campaignmonitor', name: ConnectionName });
  const listCampaigns = new ListCampaignsFlow(connection);
  const getCampaignSummary = new GetCampaignSummaryFlow(connection);
  const createDraftCampaign = new CreateDraftCampaignFlow(connection);
  const sendCampaign = new SendCampaignFlow(connection);
  const sendCampaignPreview = new SendCampaignPreviewFlow(connection);
  const unscheduleCampaign = new UnscheduleCampaignFlow(connection);
  const deleteCampaign = new DeleteCampaignFlow(connection);
  const listSegments = new ListSegmentsFlow(connection);
  const getSegment = new GetSegmentFlow(connection);
  const createSegment = new CreateSegmentFlow(connection);
  const updateSegment = new UpdateSegmentFlow(connection);
  const deleteSegment = new DeleteSegmentFlow(connection);
  const getList = new GetListFlow(connection);
  const createList = new CreateListFlow(connection);
  const updateList = new UpdateListFlow(connection);
  const deleteList = new DeleteListFlow(connection);
  const listSubscribers = new ListSubscribersFlow(connection);
  const listSubscriberLists = new ListSubscriberListsFlow(connection);
  const getSubscriber = new GetSubscriberFlow(connection);
  const upsertSubscriber = new UpsertSubscriberFlow(connection);
  const updateSubscriber = new UpdateSubscriberFlow(connection);
  const deleteSubscriber = new DeleteSubscriberFlow(connection);
  const unsubscribeSubscriber = new UnsubscribeSubscriberFlow(connection);
  const registry = new Registry([
    listCampaigns,
    getCampaignSummary,
    createDraftCampaign,
    sendCampaign,
    sendCampaignPreview,
    unscheduleCampaign,
    deleteCampaign,
    listSegments,
    getSegment,
    createSegment,
    updateSegment,
    deleteSegment,
    getList,
    createList,
    updateList,
    deleteList,
    listSubscribers,
    listSubscriberLists,
    getSubscriber,
    upsertSubscriber,
    updateSubscriber,
    deleteSubscriber,
    unsubscribeSubscriber
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-campaignmonitor-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, listCampaigns, ListCampaignsInputSchema.parse, cases.get('listCampaigns')!, pending);
    await verifyFlow(client, getCampaignSummary, GetCampaignSummaryInputSchema.parse, cases.get('getCampaignSummary')!, pending);
    await verifyFlow(client, createDraftCampaign, CreateDraftCampaignInputSchema.parse, cases.get('createDraftCampaign')!, pending);
    await verifyFlow(client, sendCampaign, SendCampaignInputSchema.parse, cases.get('sendCampaign')!, pending);
    await verifyFlow(client, sendCampaignPreview, SendCampaignPreviewInputSchema.parse, cases.get('sendCampaignPreview')!, pending);
    await verifyFlow(client, unscheduleCampaign, UnscheduleCampaignInputSchema.parse, cases.get('unscheduleCampaign')!, pending);
    await verifyFlow(client, deleteCampaign, DeleteCampaignInputSchema.parse, cases.get('deleteCampaign')!, pending);
    await verifyFlow(client, listSegments, ListSegmentsInputSchema.parse, cases.get('listSegments')!, pending);
    await verifyFlow(client, getSegment, GetSegmentInputSchema.parse, cases.get('getSegment')!, pending);
    await verifyFlow(client, createSegment, CreateSegmentInputSchema.parse, cases.get('createSegment')!, pending);
    await verifyFlow(client, updateSegment, UpdateSegmentInputSchema.parse, cases.get('updateSegment')!, pending);
    await verifyFlow(client, deleteSegment, DeleteSegmentInputSchema.parse, cases.get('deleteSegment')!, pending);
    await verifyFlow(client, getList, GetListInputSchema.parse, cases.get('getList')!, pending);
    await verifyFlow(client, createList, CreateListInputSchema.parse, cases.get('createList')!, pending);
    await verifyFlow(client, updateList, UpdateListInputSchema.parse, cases.get('updateList')!, pending);
    await verifyFlow(client, deleteList, DeleteListInputSchema.parse, cases.get('deleteList')!, pending);
    await verifyFlow(client, listSubscribers, ListSubscribersInputSchema.parse, cases.get('listSubscribers')!, pending);
    await verifyFlow(client, listSubscriberLists, ListSubscriberListsInputSchema.parse, cases.get('listSubscriberLists')!, pending);
    await verifyFlow(client, getSubscriber, GetSubscriberInputSchema.parse, cases.get('getSubscriber')!, pending);
    await verifyFlow(client, upsertSubscriber, UpsertSubscriberInputSchema.parse, cases.get('upsertSubscriber')!, pending);
    await verifyFlow(client, updateSubscriber, UpdateSubscriberInputSchema.parse, cases.get('updateSubscriber')!, pending);
    await verifyFlow(client, deleteSubscriber, DeleteSubscriberInputSchema.parse, cases.get('deleteSubscriber')!, pending);
    await verifyFlow(client, unsubscribeSubscriber, UnsubscribeSubscriberInputSchema.parse, cases.get('unsubscribeSubscriber')!, pending);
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
  const flowID = `campaignmonitor-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput(exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
  expect(pending).toHaveLength(0);
}
