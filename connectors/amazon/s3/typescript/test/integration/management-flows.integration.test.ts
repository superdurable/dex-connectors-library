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
import * as s3 from '../../src/index.js';
import { ConnectionName } from '../../examples/report-archive/flow/workflow.js';
import * as flows from '../../examples/report-archive/operations.js';

interface Exchange {
  method: string;
  path: string;
  query?: Record<string, string[]>;
  requestHeaders: Record<string, string[]>;
  requestBody?: string;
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

it('runs S3 bucket, folder and binary operations and confirms a copy before resending', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../../conformance/connectors/amazon/s3/scenarios.json', import.meta.url);
  const { scenarios } = s3.parseExactIntegerJSON(readFileSync(fixture, 'utf8')) as { scenarios: Scenario[] };
  const byName = new Map(scenarios.map(scenario => [scenario.name, scenario]));
  const pending: Exchange[] = [];
  let copyMarker = '';
  const provider = new s3.S3Client({
    endpoint: 'http://127.0.0.1:12345', defaultBucket: 'acme-reports', region: 'eu-west-1',
  }, {
    resolve: async () => ({
      accessKeyId: new SecretString('AKIAS3CONNECTORTEST1'),
      secretAccessKey: new SecretString('s3-connector-test/secret+value'),
    }),
  }, {
    now: () => new Date('2026-10-25T09:00:00Z'),
    send: async request => {
      const exchange = pending.shift();
      if (!exchange) throw new Error('unexpected S3 request');
      const url = new URL(request.url);
      expect(request.method).toBe(exchange.method);
      expect(decodeURIComponent(url.pathname)).toBe(exchange.path);
      const query = Object.entries(exchange.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      expect(request.body ? Buffer.from(request.body).toString() : '').toBe(exchange.requestBody ?? '');
      const actualHeaders = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [name, expected] of Object.entries(exchange.requestHeaders)) {
        const header = name.toLowerCase();
        const actual = actualHeaders.get(header);
        if (header === 'x-amz-meta-dex-idempotency-key') {
          expect(actual).toBeTruthy();
          copyMarker = actual!;
        } else if (header === 'authorization' && actualHeaders.has('x-amz-meta-dex-idempotency-key')) {
          expect(actual).toContain('/eu-west-1/s3/aws4_request');
        } else {
          expect(actual).toBe(expected[0]);
        }
      }
      const headers = Object.fromEntries(Object.entries(exchange.headers).map(([name, value]) =>
        [name.toLowerCase(), name === 'X-Amz-Meta-Dex-Idempotency-Key' ? copyMarker : value]));
      return { status: exchange.status, headers, body: Buffer.from(exchange.body) };
    },
  });
  const connection = s3.newConnection(provider, { provider: 'amazon-s3', name: ConnectionName });
  const listBuckets = new flows.ListBucketsFlow(connection);
  const deleteBucket = new flows.DeleteBucketFlow(connection);
  const createFolder = new flows.CreateFolderFlow(connection);
  const deleteFolder = new flows.DeleteFolderFlow(connection);
  const listFolders = new flows.ListFoldersFlow(connection);
  const getObjectBytes = new flows.GetObjectBytesFlow(connection);
  const deleteObject = new flows.DeleteObjectFlow(connection);
  const createBucket = new flows.CreateBucketFlow(connection);
  const copyObject = new flows.CopyObjectFlow(connection);
  const registry = new Registry([
    listBuckets,
    deleteBucket,
    createFolder,
    deleteFolder,
    listFolders,
    getObjectBytes,
    deleteObject,
    createBucket,
    copyObject,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-s3-management-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(client, listBuckets, s3.ListBucketsInputSchema.parse, byName.get('bucket-list-listed')!, pending);
    await verify(client, deleteBucket, s3.DeleteBucketInputSchema.parse, byName.get('bucket-delete-deleted')!, pending);
    await verify(client, createFolder, s3.CreateFolderInputSchema.parse, byName.get('folder-create-created')!, pending);
    await verify(client, deleteFolder, s3.DeleteFolderInputSchema.parse, byName.get('folder-delete-deleted')!, pending);
    await verify(client, listFolders, s3.ListFoldersInputSchema.parse, byName.get('folder-list-listed')!, pending);
    await verify(client, getObjectBytes, s3.GetObjectBytesInputSchema.parse, byName.get('bytes-binary-with-null')!, pending);
    await verify(client, deleteObject, s3.DeleteObjectInputSchema.parse, byName.get('delete-deleted')!, pending);
    await verify(client, createBucket, s3.CreateBucketInputSchema.parse, byName.get('bucket-create-created')!, pending);
    await verify(client, copyObject, s3.CopyObjectInputSchema.parse, byName.get('copy-readback-after-ambiguous-response')!, pending);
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
  const id = `s3-typescript-${scenario.name}-${randomUUID()}`;
  await client.startFlow(flow, id, parse(scenario.input));
  const result = await client.waitForFlow(id, 30_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput(s3.exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
  expect(pending).toHaveLength(0);
}
