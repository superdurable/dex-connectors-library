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
import { Client as UnsplashClient } from '../../src/client.js';
import { newConnection, ListPhotosInputSchema, GetRandomPhotoInputSchema, SearchCollectionsInputSchema, ListCollectionsInputSchema, GetCollectionInputSchema, ListCollectionPhotosInputSchema, GetUserInputSchema, ListUserPhotosInputSchema, SearchUsersInputSchema, ListTopicsInputSchema, GetTopicInputSchema, ListTopicPhotosInputSchema, TrackPhotoDownloadInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/photo-search/flow.js';
import { ListPhotosFlow, GetRandomPhotoFlow, SearchCollectionsFlow, ListCollectionsFlow, GetCollectionFlow, ListCollectionPhotosFlow, GetUserFlow, ListUserPhotosFlow, SearchUsersFlow, ListTopicsFlow, GetTopicFlow, ListTopicPhotosFlow, TrackPhotoDownloadFlow } from '../../examples/photo-search/operations.js';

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

it('runs Unsplash resource Flows through a Dex Worker and retries download tracking', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/unsplash/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'listPhotos-success',
    'getRandomPhoto-success',
    'searchCollections-success',
    'listCollections-success',
    'getCollection-exact-numeric-id',
    'listCollectionPhotos-success',
    'getUser-success',
    'listUserPhotos-success',
    'searchUsers-success',
    'listTopics-success',
    'getTopic-success',
    'listTopicPhotos-success',
    'trackPhotoDownload-success',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  const trackingTarget = 'GET /photos/office-1/download';
  const received: string[] = [];
  const provider = new UnsplashClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ accessKey: new SecretString('unsplash-test-key') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${decodeURIComponent(url.pathname)}`;
      const response = replies.get(target);
      if (!response) throw new Error('no Unsplash fixture for ' + url.pathname);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body: unknown = request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined;
      expect(body).toEqual(response.requestBody);
      expect(headers.get('idempotency-key')).toBeUndefined();
      received.push(target);
      if (target === trackingTarget && received.filter(item => item === target).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'unsplash', name: ConnectionName });
  const listPhotos = new ListPhotosFlow(connection);
  const getRandomPhoto = new GetRandomPhotoFlow(connection);
  const searchCollections = new SearchCollectionsFlow(connection);
  const listCollections = new ListCollectionsFlow(connection);
  const getCollection = new GetCollectionFlow(connection);
  const listCollectionPhotos = new ListCollectionPhotosFlow(connection);
  const getUser = new GetUserFlow(connection);
  const listUserPhotos = new ListUserPhotosFlow(connection);
  const searchUsers = new SearchUsersFlow(connection);
  const listTopics = new ListTopicsFlow(connection);
  const getTopic = new GetTopicFlow(connection);
  const listTopicPhotos = new ListTopicPhotosFlow(connection);
  const trackPhotoDownload = new TrackPhotoDownloadFlow(connection);
  const registry = new Registry([listPhotos, getRandomPhoto, searchCollections, listCollections, getCollection, listCollectionPhotos, getUser, listUserPhotos, searchUsers, listTopics, getTopic, listTopicPhotos, trackPhotoDownload]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-unsplash-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, listPhotos, ListPhotosInputSchema.parse, cases.get('listPhotos')!);
    await verifyFlow(client, getRandomPhoto, GetRandomPhotoInputSchema.parse, cases.get('getRandomPhoto')!);
    await verifyFlow(client, searchCollections, SearchCollectionsInputSchema.parse, cases.get('searchCollections')!);
    await verifyFlow(client, listCollections, ListCollectionsInputSchema.parse, cases.get('listCollections')!);
    await verifyFlow(client, getCollection, GetCollectionInputSchema.parse, cases.get('getCollection')!);
    await verifyFlow(client, listCollectionPhotos, ListCollectionPhotosInputSchema.parse, cases.get('listCollectionPhotos')!);
    await verifyFlow(client, getUser, GetUserInputSchema.parse, cases.get('getUser')!);
    await verifyFlow(client, listUserPhotos, ListUserPhotosInputSchema.parse, cases.get('listUserPhotos')!);
    await verifyFlow(client, searchUsers, SearchUsersInputSchema.parse, cases.get('searchUsers')!);
    await verifyFlow(client, listTopics, ListTopicsInputSchema.parse, cases.get('listTopics')!);
    await verifyFlow(client, getTopic, GetTopicInputSchema.parse, cases.get('getTopic')!);
    await verifyFlow(client, listTopicPhotos, ListTopicPhotosInputSchema.parse, cases.get('listTopicPhotos')!);
    await verifyFlow(client, trackPhotoDownload, TrackPhotoDownloadInputSchema.parse, cases.get('trackPhotoDownload')!);
    expect(received.sort()).toEqual([...replies.keys(), trackingTarget].sort());
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario) {
  const flowID = `unsplash-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
