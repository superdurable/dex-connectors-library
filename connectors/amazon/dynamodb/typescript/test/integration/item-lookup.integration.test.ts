// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { AmazonDynamoDBClient } from '../../src/client.js';
import { newConnection, type ItemPage, type ItemResult, type ItemWriteResult, type Credentials } from '../../src/index.js';
import { ConnectionName, ItemLookupFlow } from '../../examples/item-lookup/flow.js';
import { ItemLifecycleFlow, ItemScanFlow } from '../../examples/item-lookup/lifecycle.js';

it('runs item reads and writes through real Dex and retries a temporary refusal', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const targets: string[] = [];
  const bodies: unknown[] = [];
  const key = { pk: { S: 'example' } };
  const server = createServer(async (request, response) => {
    if (!request.headers.authorization?.includes('/eu-west-1/dynamodb/aws4_request')) { response.writeHead(401).end(); return; }
    const header = request.headers['x-amz-target'];
    if (request.method !== 'POST' || request.url !== '/' || typeof header !== 'string') { response.writeHead(404).end(); return; }
    const target = header.replace('DynamoDB_20120810.', '');
    targets.push(target);
    const chunks: Buffer[] = [];
    for await (const chunk of request) chunks.push(Buffer.from(chunk));
    const body = JSON.parse(Buffer.concat(chunks).toString()) as Record<string, unknown>;
    bodies.push(body);
    const answer = (status: number, value: unknown) => response.writeHead(status, { 'Content-Type': 'application/json' }).end(JSON.stringify(value));
    if ((target === 'GetItem' || target === 'PutItem') && targets.indexOf(target) === targets.length - 1) {
      answer(503, {}); return;
    }
    if (target === 'GetItem') { answer(200, { Item: key }); return; }
    if (target === 'Scan') {
      answer(200, body.ExclusiveStartKey ? { Items: [], Count: 0 } : { Items: [key], Count: 1, LastEvaluatedKey: key });
      return;
    }
    answer(200, {});
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Amazon DynamoDB fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-dynamodb-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { accessKeyId: new SecretString('AKIADYNAMOCONNECTOR'), secretAccessKey: new SecretString('dynamodb-test-secret'), sessionToken: new SecretString('') };
  const provider = new AmazonDynamoDBClient({ endpoint: `http://127.0.0.1:${address.port}`, region: 'eu-west-1' }, {
    resolve: async () => credentials,
  });
  const connection = newConnection(provider, { provider: 'amazon-dynamodb', name: ConnectionName });
  const flow = new ItemLookupFlow(connection);
  const scan = new ItemScanFlow(connection);
  const lifecycle = new ItemLifecycleFlow(connection);
  const registry = new Registry([flow, scan, lifecycle]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `dynamodb-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { tableName: 'Examples', key: { pk: { S: 'example' } }, consistentRead: false });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<ItemResult>().item).toEqual({ pk: { S: 'example' } });
    const scanId = `dynamodb-scan-typescript-${randomUUID()}`;
    await client.startFlow(scan, scanId, { tableName: 'Examples', limit: 1 });
    const scanResult = await client.waitForFlow(scanId, 30_000);
    expect(scanResult.status, scanResult.errorMessage).toBe('completed');
    const page = scanResult.singleOutput<ItemPage>();
    expect(page.items).toEqual([key]);
    expect(page.lastEvaluatedKey).toEqual(key);

    const nextId = `dynamodb-next-page-typescript-${randomUUID()}`;
    await client.startFlow(scan, nextId, { tableName: 'Examples', limit: 1, exclusiveStartKey: page.lastEvaluatedKey ?? undefined });
    const nextResult = await client.waitForFlow(nextId, 30_000);
    expect(nextResult.status, nextResult.errorMessage).toBe('completed');
    expect(nextResult.singleOutput<ItemPage>().lastEvaluatedKey).toEqual({});

    const lifecycleId = `dynamodb-lifecycle-typescript-${randomUUID()}`;
    await client.startFlow(lifecycle, lifecycleId, { tableName: 'Examples', partitionKeyName: 'pk', partitionKeyValue: 'example' });
    const lifecycleResult = await client.waitForFlow(lifecycleId, 30_000);
    expect(lifecycleResult.status, lifecycleResult.errorMessage).toBe('completed');
    expect(lifecycleResult.singleOutput<ItemWriteResult>().applied).toBe(true);
    expect(targets).toEqual(['GetItem', 'GetItem', 'Scan', 'Scan', 'PutItem', 'PutItem', 'UpdateItem', 'DeleteItem']);
    const lookup = { TableName: 'Examples', Key: key, ConsistentRead: false };
    const put = { TableName: 'Examples', Item: { ...key, dex_example_status: { S: 'initial' } } };
    expect(bodies).toEqual([
      lookup, lookup,
      { TableName: 'Examples', Limit: 1 },
      { TableName: 'Examples', Limit: 1, ExclusiveStartKey: key },
      put, put,
      { TableName: 'Examples', Key: key, UpdateExpression: 'SET #a0 = :v0',
        ExpressionAttributeNames: { '#a0': 'dex_example_status' },
        ExpressionAttributeValues: { ':v0': { S: 'updated' } } },
      { TableName: 'Examples', Key: key },
    ]);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
