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
import { SQSClient } from '../../src/client.js';
import { newConnection, CreateQueueInputSchema, ListQueuesInputSchema, QueueNameInputSchema, QueueURLInputSchema, SendMessageInputSchema, SetQueueAttributeInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/queue-consumer/flow.js';
import { SendMessageFlow, ListQueuesFlow, CreateQueueFlow, GetQueueURLFlow, GetQueueAttributesFlow, SetQueueAttributeFlow, DeleteQueueFlow } from '../../examples/queue-consumer/operations.js';

interface ResourceScenario {
  name: string;
  operation: string;
  input: unknown;
  exchanges: {
    path: string;
    body: string;
    headers: Record<string, string>;
    method: string;
    status: number;
    requestBody: Record<string, unknown>;
    requestHeaders: Record<string, string[]>;
  }[];
  expected: { output: unknown };
}

it('runs all AmazonSQS operation Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../../conformance/connectors/amazon/sqs/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames: Record<string, string> = {"sendMessage": "sendMessage-fifo", "listQueues": "listQueues-happy", "createQueue": "createQueue-happy", "getQueueURL": "getQueueURL-happy", "getQueueAttributes": "getQueueAttributes-happy", "setQueueAttribute": "setQueueAttribute-happy", "deleteQueue": "deleteQueue-happy"};
  const cases = new Map(scenarios.filter(scenario =>
    scenario.name === sampleNames[scenario.operation],
  ).map(scenario => [
    'AmazonSQS' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [exchange.requestHeaders['X-Amz-Target']?.[0], exchange];
  }));
  const received: string[] = [];
  const sendIds: unknown[] = [];
  const provider = new SQSClient({ endpoint: 'http://127.0.0.1:12345', region: 'eu-west-1' }, {
    resolve: async () => ({
      accessKeyId: new SecretString('AKIASQSCONNECTORTEST'),
      secretAccessKey: new SecretString('sqs-connector-test/secret+value'),
    }),
  }, {
    now: () => new Date('2026-10-30T00:00:00Z'),
    send: async request => {
      const requestHeaders = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      const action = requestHeaders.get('x-amz-target') ?? '';
      const response = replies.get(action);
      if (!response) throw new Error('no Go fixture for ' + action);
      expect(request.method).toBe(response.method);
      expect(new URL(request.url).pathname).toBe(response.path);
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        const name = header.toLowerCase();
        if (action !== 'AmazonSQS.SendMessage' || name !== 'authorization') expect(requestHeaders.get(name)).toBe(values[0]);
      }
      const body = JSON.parse(Buffer.from(request.body ?? []).toString()) as Record<string, unknown>;
      received.push(action);
      if (action === 'AmazonSQS.SendMessage') {
        const { MessageDeduplicationId: ignored, ...expected } = response.requestBody;
        expect(typeof ignored).toBe('string');
        const { MessageDeduplicationId: deduplicationId, ...message } = body;
        expect(deduplicationId).toMatch(/^[0-9a-f-]{36}$/);
        expect(requestHeaders.get('authorization')).toMatch(/^AWS4-HMAC-SHA256 Credential=AKIASQSCONNECTORTEST\//);
        expect(message).toEqual(expected);
        sendIds.push(deduplicationId);
        if (sendIds.length === 1) return { status: 503, headers: {}, body: new Uint8Array() };
      } else {
        expect(body).toEqual(response.requestBody);
      }
      return {
        status: response.status,
        headers: Object.fromEntries(Object.entries(response.headers).map(([name, value]) => [name.toLowerCase(), value])),
        body: Buffer.from(response.body),
      };
    },
  });
  const connection = newConnection(provider, { provider: 'amazon-sqs', name: ConnectionName });
  const sendMessage = new SendMessageFlow(connection);
  const listQueues = new ListQueuesFlow(connection);
  const createQueue = new CreateQueueFlow(connection);
  const getQueueURL = new GetQueueURLFlow(connection);
  const getQueueAttributes = new GetQueueAttributesFlow(connection);
  const setQueueAttribute = new SetQueueAttributeFlow(connection);
  const deleteQueue = new DeleteQueueFlow(connection);
  const registry = new Registry([
    sendMessage,
    listQueues,
    createQueue,
    getQueueURL,
    getQueueAttributes,
    setQueueAttribute,
    deleteQueue,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-amazon-sqs-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, sendMessage, SendMessageInputSchema.parse, cases);
    await verifyResourceFlow(client, listQueues, ListQueuesInputSchema.parse, cases);
    await verifyResourceFlow(client, createQueue, CreateQueueInputSchema.parse, cases);
    await verifyResourceFlow(client, getQueueURL, QueueNameInputSchema.parse, cases);
    await verifyResourceFlow(client, getQueueAttributes, QueueURLInputSchema.parse, cases);
    await verifyResourceFlow(client, setQueueAttribute, SetQueueAttributeInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteQueue, QueueURLInputSchema.parse, cases);
    expect(received.sort()).toEqual([...replies.keys(), 'AmazonSQS.SendMessage'].sort());
    expect(sendIds).toHaveLength(2);
    expect(sendIds[0]).toBe(sendIds[1]);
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
  const flowId = 'amazon-sqs-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
