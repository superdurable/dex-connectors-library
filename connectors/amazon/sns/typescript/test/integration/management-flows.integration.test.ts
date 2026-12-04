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
import { AmazonSNSClient } from '../../src/client.js';
import { newConnection, CreateTopicInputSchema, ListSubscriptionsByTopicInputSchema, ListSubscriptionsInputSchema, PublishMessageInputSchema, SetSubscriptionAttributeInputSchema, SetTopicAttributeInputSchema, SubscribeEndpointInputSchema, SubscriptionARNInputSchema, TopicARNInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/topic-listing/flow.js';
import { CreateTopicFlow, DeleteTopicFlow, SetTopicAttributeFlow, GetTopicAttributesFlow, PublishMessageFlow, SubscribeEndpointFlow, ListSubscriptionsByTopicFlow, ListSubscriptionsFlow, GetSubscriptionAttributesFlow, SetSubscriptionAttributeFlow, UnsubscribeEndpointFlow } from '../../examples/topic-listing/operations.js';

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
    form?: Record<string, string[]>;
    status: number;
    headers: Record<string, string[]>;
    body: string;
  }[];
}

it('runs Amazon SNS Flows and retries Publish after a provider 503', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../../conformance/connectors/amazon/sns/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'createTopic-success',
    'deleteTopic-success',
    'setTopicAttribute-success',
    'topic-get-found',
    'publishMessage-retry-503-then-acknowledged',
    'sub-create-subscribed',
    'sub-list-topic-page',
    'sub-list-all-page',
    'sub-get-found',
    'sub-set-updated',
    'sub-delete-missing',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const pending: ResourceScenario['exchanges'] = [];
  const provider = new AmazonSNSClient({ endpoint: 'http://127.0.0.1:12345', region: 'eu-west-1' }, {
    resolve: async () => ({
      accessKeyId: new SecretString('AKIASNSCONNECTOR'),
      secretAccessKey: new SecretString('sns-test-secret'),
      sessionToken: new SecretString(''),
    }),
  }, {
    now: () => new Date('2026-10-30T00:00:00Z'),
    send: async request => {
      const response = pending.shift();
      if (!response) throw new TypeError('no Amazon SNS fixture for this request');
      const url = new URL(request.url);
      expect(request.method).toBe(response.method);
      expect(decodeURIComponent(url.pathname)).toBe(response.path);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const form = Object.entries(response.form ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      const body = new URLSearchParams(request.body ? Buffer.from(request.body).toString() : '');
      expect([...body].sort()).toEqual(form.sort());
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      expect(headers.get('idempotency-key')).toBeUndefined();
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'amazon-sns', name: ConnectionName });
  const createTopic = new CreateTopicFlow(connection);
  const deleteTopic = new DeleteTopicFlow(connection);
  const setTopicAttribute = new SetTopicAttributeFlow(connection);
  const getTopicAttributes = new GetTopicAttributesFlow(connection);
  const publishMessage = new PublishMessageFlow(connection);
  const subscribeEndpoint = new SubscribeEndpointFlow(connection);
  const listSubscriptionsByTopic = new ListSubscriptionsByTopicFlow(connection);
  const listSubscriptions = new ListSubscriptionsFlow(connection);
  const getSubscriptionAttributes = new GetSubscriptionAttributesFlow(connection);
  const setSubscriptionAttribute = new SetSubscriptionAttributeFlow(connection);
  const unsubscribeEndpoint = new UnsubscribeEndpointFlow(connection);
  const registry = new Registry([
    createTopic,
    deleteTopic,
    setTopicAttribute,
    getTopicAttributes,
    publishMessage,
    subscribeEndpoint,
    listSubscriptionsByTopic,
    listSubscriptions,
    getSubscriptionAttributes,
    setSubscriptionAttribute,
    unsubscribeEndpoint
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-sns-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, createTopic, CreateTopicInputSchema.parse, cases.get('createTopic')!, pending);
    await verifyFlow(client, deleteTopic, TopicARNInputSchema.parse, cases.get('deleteTopic')!, pending);
    await verifyFlow(client, setTopicAttribute, SetTopicAttributeInputSchema.parse, cases.get('setTopicAttribute')!, pending);
    await verifyFlow(client, getTopicAttributes, TopicARNInputSchema.parse, cases.get('getTopicAttributes')!, pending);
    await verifyFlow(client, publishMessage, PublishMessageInputSchema.parse, cases.get('publishMessage')!, pending);
    await verifyFlow(client, subscribeEndpoint, SubscribeEndpointInputSchema.parse, cases.get('subscribeEndpoint')!, pending);
    await verifyFlow(client, listSubscriptionsByTopic, ListSubscriptionsByTopicInputSchema.parse, cases.get('listSubscriptionsByTopic')!, pending);
    await verifyFlow(client, listSubscriptions, ListSubscriptionsInputSchema.parse, cases.get('listSubscriptions')!, pending);
    await verifyFlow(client, getSubscriptionAttributes, SubscriptionARNInputSchema.parse, cases.get('getSubscriptionAttributes')!, pending);
    await verifyFlow(client, setSubscriptionAttribute, SetSubscriptionAttributeInputSchema.parse, cases.get('setSubscriptionAttribute')!, pending);
    await verifyFlow(client, unsubscribeEndpoint, SubscriptionARNInputSchema.parse, cases.get('unsubscribeEndpoint')!, pending);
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
  const flowID = `sns-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
  expect(pending).toHaveLength(0);
}
