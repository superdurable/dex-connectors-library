// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import dns from 'node:dns';
import { Int32, ObjectId } from 'bson';
import { MongoClient, MongoNetworkError, MongoServerError } from 'mongodb';
import { SecretString, type Call } from '@superdurable/connectors-sdk';
import { afterEach, expect, it, vi } from 'vitest';
import { MongoDBClient } from '../src/client.js';

const call = { id: 'mongodb-ts-test', context: {} } as Call;

afterEach(() => { vi.restoreAllMocks(); });

function nativeDriverClient(connectionUri: string) {
  return new MongoDBClient({ database: 'example' }, {
    resolve: async () => ({ connectionUri: new SecretString(connectionUri) }),
  });
}

function fixture(documents: Array<Record<string, unknown>> | Error, maxDocuments = 100, maxResponseBytes = 1_048_576) {
  let requestedLimit = 0;
  let submittedFilter: unknown;
  let requests = 0;
  let submittedPipeline: unknown;
  function cursor() {
    return {
      async *[Symbol.asyncIterator]() {
        if (documents instanceof Error) throw documents;
        yield* documents;
      },
      async close() {},
    };
  }
  const driver = {
    async connect() { return this; },
    async close() {},
    db() { return { collection() { return {
      find(filter: unknown) {
        requests++;
        submittedFilter = filter;
        return { limit(count: number) { requestedLimit = count; return cursor(); } };
      },
      aggregate(pipeline: unknown) {
        requests++;
        submittedPipeline = pipeline;
        return cursor();
      },
    }; } }; },
  } as unknown as MongoClient;
  const client = new MongoDBClient({ database: 'example', maxDocuments, maxResponseBytes }, {
    resolve: async () => ({ connectionUri: new SecretString('mongodb://reader:secret@localhost:27017') }),
  }, { createDriver: () => driver });
  return { client, metrics: () => ({ requestedLimit, submittedFilter, submittedPipeline, requests }) };
}

it('preserves canonical Extended JSON and fetches one extra document', async () => {
  const { client, metrics } = fixture([{ _id: new ObjectId('507f1f77bcf86cd799439011'), count: new Int32(3) }]);
  const result = await client.findDocuments().invoke(call, { collection: 'orders', filter: { status: 'active' } });
  expect(result).toMatchObject({ kind: 'branch', branch: 'found', value: {
    documents: [{ _id: { $oid: '507f1f77bcf86cd799439011' }, count: { $numberInt: '3' } }],
  } });
  expect(metrics()).toMatchObject({ requestedLimit: 101, submittedFilter: { status: 'active' }, requests: 1 });
});

it('truncates by document count and rejects JavaScript before provider I/O', async () => {
  const { client, metrics } = fixture([{ status: 'first' }, { status: 'second' }], 1);
  const result = await client.findDocuments().invoke(call, { collection: 'orders', filter: {} });
  expect(result).toMatchObject({ kind: 'branch', branch: 'truncated', value: { documents: [{ status: 'first' }] } });
  const invalid = await client.findDocuments().invoke(call, { collection: 'orders', filter: { $where: 'return true' } });
  expect(invalid).toMatchObject({ kind: 'branch', branch: 'defect' });
  expect(metrics().requests).toBe(1);
});

it('classifies response byte limits, command rejection, and network retry', async () => {
  const small = fixture([{ status: 'active' }], 100, 8);
  expect(await small.client.findDocuments().invoke(call, { collection: 'orders', filter: {} })).toMatchObject({
    kind: 'branch', branch: 'truncated', value: { documents: [] },
  });
  const rejected = fixture(new MongoServerError({ ok: 0, code: 13, errmsg: 'unauthorized' }));
  expect(await rejected.client.findDocuments().invoke(call, { collection: 'orders', filter: {} })).toMatchObject({
    kind: 'branch', branch: 'providerRejected',
  });
  const unavailable = fixture(new MongoNetworkError('network lost'));
  expect(await unavailable.client.findDocuments().invoke(call, { collection: 'orders', filter: {} })).toMatchObject({
    kind: 'retry', failure: { kind: 'TRANSPORT' },
  });
  const retryable = fixture(new MongoServerError({
    ok: 0, code: 91, errmsg: 'not primary', errorLabels: ['RetryableReadError'],
  }));
  expect(await retryable.client.findDocuments().invoke(call, { collection: 'orders', filter: {} })).toMatchObject({
    kind: 'retry', failure: { kind: 'AVAILABILITY' },
  });
});

it.each(['ETIMEOUT', 'ESERVFAIL', 'ENOTFOUND'])('retries mongodb+srv:// DNS lookup failure %s', async (code) => {
  const resolve = vi.spyOn(dns.promises, 'resolve').mockImplementation(async (hostname: string, recordType?: string) => {
    throw Object.assign(new Error(`${code} ${hostname}`), { code, syscall: recordType === 'SRV' ? 'querySrv' : 'queryTxt', hostname });
  });
  const client = nativeDriverClient('mongodb+srv://reader:secret@cluster.example.com/example');
  expect(await client.findDocuments().invoke(call, { collection: 'orders', filter: {} })).toMatchObject({
    kind: 'retry', failure: { kind: 'TRANSPORT', message: 'MongoDB DNS lookup failed' },
  });
  expect(resolve).toHaveBeenCalledWith('_mongodb._tcp.cluster.example.com', 'SRV');
});

it('selects defect for connection URIs the native driver rejects before I/O', async () => {
  for (const connectionUri of ['mongodb://reader:secret@localhost:notaport', 'mongodb+srv://reader:secret@cluster.example.com/?directConnection=true']) {
    expect(await nativeDriverClient(connectionUri).findDocuments().invoke(call, { collection: 'orders', filter: {} })).toMatchObject({
      kind: 'branch', branch: 'defect', failure: { message: 'MongoDB connection URI was rejected' },
    });
  }
});

it('sends ordered BSON aggregate stages and returns the counted prefix', async () => {
  const { client, metrics } = fixture([{ count: new Int32(3) }, { count: new Int32(4) }], 1);
  const oid = '507f1f77bcf86cd799439011';
  const result = await client.aggregateDocuments().invoke(call, {
    collection: 'orders', pipeline: [{ $match: { _id: { $oid: oid } } }, { $count: 'count' }],
  });
  expect(metrics()).toMatchObject({ requests: 1, submittedPipeline: [
    { $match: { _id: new ObjectId(oid) } }, { $count: 'count' }, { $limit: 2 },
  ] });
  expect(result).toMatchObject({ kind: 'branch', branch: 'truncated', value: { documents: [{ count: { $numberInt: '3' } }] },
    failure: { kind: 'RESPONSE_TOO_LARGE', operation: 'aggregateDocuments' } });
});

it('rejects unsupported stages and nested writes or JavaScript before obtaining a cursor', async () => {
  const { client, metrics } = fixture([]);
  for (const pipeline of [
    null, [], [null], [{ $sort: {}, $count: 'n' }], [{ $out: 'copy' }], [{ $unknown: {} }],
    [{ $facet: { counts: [{ $merge: 'other' }] } }], [{ $lookup: { pipeline: [{ $match: { $where: 'forbidden' } }] } }],
    [{ $project: { x: { $function: {} } } }], [{ $group: { x: { $accumulator: {} } } }],
    [{ $match: { _id: { $oid: 'invalid' } } }], [{ $match: { html: '<'.repeat(11000) } }],
    Array.from({ length: 21 }, () => ({ $limit: 1 })), [{ $match: { value: 'x'.repeat(65536) } }],
  ]) {
    expect(await client.aggregateDocuments().invoke(call, { collection: 'orders', pipeline })).toMatchObject({
      kind: 'branch', branch: 'defect', failure: { kind: 'VALIDATION', operation: 'aggregateDocuments' },
    });
  }
  expect(metrics().requests).toBe(0);
});

it('sends compound sorts in Go field order including numeric keys', async () => {
  const { client, metrics } = fixture([]);
  await client.aggregateDocuments().invoke(call, {
    collection: 'orders', pipeline: [{ $sort: { z: 1, a: -1, 2: 1, 10: -1 } }],
  });
  const [sort] = metrics().submittedPipeline as [{ $sort: Map<string, unknown> }];
  expect([...sort.$sort.keys()]).toEqual(['10', '2', 'a', 'z']);
});

it('classifies aggregate failures under the aggregate identity', async () => {
  const input = { collection: 'orders', pipeline: [{ $match: {} }] };
  const invoke = (documents: Record<string, unknown>[] | Error, limit = 1024) =>
    fixture(documents, 100, limit).client.aggregateDocuments().invoke(call, input);
  expect(await invoke([])).toMatchObject({ branch: 'aggregated', value: { documents: [] } });
  expect(await invoke([{ name: 'long' }], 3)).toMatchObject({ branch: 'truncated', value: { documents: [] } });
  expect(await invoke([{ uri: 'mongodb://reader:secret@localhost:27017' }])).toMatchObject({ branch: 'defect' });
  expect(await invoke(new MongoServerError({ code: 13, errmsg: 'unauthorized' }))).toMatchObject({
    branch: 'providerRejected', failure: { operation: 'aggregateDocuments' },
  });
  expect(await invoke(new MongoServerError({ code: 91, errorLabels: ['RetryableReadError'] }))).toMatchObject({
    kind: 'retry', failure: { kind: 'AVAILABILITY', operation: 'aggregateDocuments' },
  });
  for (const error of [{ code: 50 }, { codeName: 'MaxTimeMSExpired' }, { errorLabels: ['NetworkTimeoutError'] }]) {
    expect(await invoke(new MongoServerError(error))).toMatchObject({ kind: 'retry', failure: { kind: 'TRANSPORT' } });
  }
  expect(await invoke(new MongoNetworkError('lost'))).toMatchObject({ kind: 'retry', failure: { kind: 'TRANSPORT' } });
  const cycle: Record<string, unknown> = {};
  cycle.self = cycle;
  expect(await invoke([cycle])).toMatchObject({ branch: 'invalidResponse', failure: { kind: 'PROTOCOL' } });
});
