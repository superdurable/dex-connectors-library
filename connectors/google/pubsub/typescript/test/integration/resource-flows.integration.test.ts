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
import { PubSubClient } from '../../src/client.js';
import { newConnection, AcknowledgeMessagesInputSchema, CreateSubscriptionInputSchema, CreateTopicInputSchema, DeleteSubscriptionInputSchema, DeleteTopicInputSchema, GetSubscriptionInputSchema, GetTopicInputSchema, ListSubscriptionsInputSchema, PublishMessageInputSchema, PullMessagesInputSchema, UpdateSubscriptionLabelsInputSchema, UpdateTopicLabelsInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/topics/flow.js';
import { PublishMessageFlow, PullMessagesFlow, AcknowledgeMessagesFlow, ListSubscriptionsFlow, GetSubscriptionFlow, CreateSubscriptionFlow, UpdateSubscriptionLabelsFlow, DeleteSubscriptionFlow, GetTopicFlow, CreateTopicFlow, UpdateTopicLabelsFlow, DeleteTopicFlow } from '../../examples/topics/operations.js';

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

it('runs Pub/Sub Flows with publish retries and resource conflict confirmation', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../../conformance/connectors/google/pubsub/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'publishMessage-success',
    'pullMessages-success',
    'acknowledgeMessages-success',
    'listSubscriptions-listed',
    'getSubscription-success',
    'createSubscription-conflict-match',
    'updateSubscriptionLabels-success',
    'deleteSubscription-success',
    'getTopic-success',
    'createTopic-conflict-match',
    'updateTopicLabels-success',
    'deleteTopic-success',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const pending: ResourceScenario['exchanges'] = [];
  const provider = new PubSubClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({
      oauthClientId: 'synthetic-client-id', oauthClientSecret: new SecretString('synthetic-client-secret'),
      accessToken: new SecretString('test-google-pubsub-token'), refreshToken: new SecretString('synthetic-refresh-token'),
    }),
  }, {
    send: async request => {
      const response = pending.shift();
      if (!response) throw new TypeError('no Pub/Sub fixture for this request');
      const url = new URL(request.url);
      expect(request.method).toBe(response.method);
      expect(decodeURIComponent(url.pathname)).toBe(response.path);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body = request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined;
      expect(body).toEqual(response.requestBody);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      expect(headers.get('idempotency-key')).toBeUndefined();
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'google-pubsub', name: ConnectionName });
  const publishMessage = new PublishMessageFlow(connection);
  const pullMessages = new PullMessagesFlow(connection);
  const acknowledgeMessages = new AcknowledgeMessagesFlow(connection);
  const listSubscriptions = new ListSubscriptionsFlow(connection);
  const getSubscription = new GetSubscriptionFlow(connection);
  const createSubscription = new CreateSubscriptionFlow(connection);
  const updateSubscriptionLabels = new UpdateSubscriptionLabelsFlow(connection);
  const deleteSubscription = new DeleteSubscriptionFlow(connection);
  const getTopic = new GetTopicFlow(connection);
  const createTopic = new CreateTopicFlow(connection);
  const updateTopicLabels = new UpdateTopicLabelsFlow(connection);
  const deleteTopic = new DeleteTopicFlow(connection);
  const registry = new Registry([
    publishMessage,
    pullMessages,
    acknowledgeMessages,
    listSubscriptions,
    getSubscription,
    createSubscription,
    updateSubscriptionLabels,
    deleteSubscription,
    getTopic,
    createTopic,
    updateTopicLabels,
    deleteTopic
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-google-pubsub-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const publishRefusal = scenarios.find(scenario => scenario.name === 'publishMessage-final503')!.exchanges[0]!;
    pending.push({ ...publishRefusal, headers: {} });
    await verifyFlow(client, publishMessage, PublishMessageInputSchema.parse, cases.get('publishMessage')!, pending);
    await verifyFlow(client, pullMessages, PullMessagesInputSchema.parse, cases.get('pullMessages')!, pending);
    await verifyFlow(client, acknowledgeMessages, AcknowledgeMessagesInputSchema.parse, cases.get('acknowledgeMessages')!, pending);
    await verifyFlow(client, listSubscriptions, ListSubscriptionsInputSchema.parse, cases.get('listSubscriptions')!, pending);
    await verifyFlow(client, getSubscription, GetSubscriptionInputSchema.parse, cases.get('getSubscription')!, pending);
    await verifyFlow(client, createSubscription, CreateSubscriptionInputSchema.parse, cases.get('createSubscription')!, pending);
    await verifyFlow(client, updateSubscriptionLabels, UpdateSubscriptionLabelsInputSchema.parse, cases.get('updateSubscriptionLabels')!, pending);
    await verifyFlow(client, deleteSubscription, DeleteSubscriptionInputSchema.parse, cases.get('deleteSubscription')!, pending);
    await verifyFlow(client, getTopic, GetTopicInputSchema.parse, cases.get('getTopic')!, pending);
    await verifyFlow(client, createTopic, CreateTopicInputSchema.parse, cases.get('createTopic')!, pending);
    await verifyFlow(client, updateTopicLabels, UpdateTopicLabelsInputSchema.parse, cases.get('updateTopicLabels')!, pending);
    await verifyFlow(client, deleteTopic, DeleteTopicInputSchema.parse, cases.get('deleteTopic')!, pending);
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
  const flowID = `google-pubsub-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput(jsonCodec<unknown>())).toEqual(scenario.expected.output);
  expect(pending).toHaveLength(0);
}
