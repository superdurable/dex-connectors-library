// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newMutationBranch, newMutationRetry, newQueryBranch, newQueryRetry, type Call, type Failure, type Mutation, type MutationAttempt, type Query, type QueryAttempt } from '@superdurable/connectors-sdk';
import { encodeQueryValues } from '@superdurable/connectors-sdk/providerhttp';
import type { PineconeClient, PineconeExchangeFailure } from './client.js';
import { QueryVectorsDefinition, UpsertVectorsDefinition, FetchVectorsDefinition, ListVectorIDsDefinition, DescribeIndexStatsDefinition, UpdateVectorDefinition, DeleteVectorsDefinition, ClearNamespaceDefinition } from './generated/definitions.js';
import type { QueryVectorsInput, QueryVectorsOutput, UpsertVectorsInput, UpsertVectorsOutput, ClearNamespaceInput, DeleteVectorsInput, DescribeIndexStatsInput, FetchVectorsInput, FetchedVector, FetchedVectors, IndexStats, ListVectorIDsInput, UpdateVectorInput, VectorAction, VectorIDPage } from './generated/models.js';

const emptyUpsert: UpsertVectorsOutput = { upsertedCount: 0 };
const emptyQuery: QueryVectorsOutput = { data: null };

/** Replace vector IDs in one namespace using a repeat-safe mutation. */
export class UpsertVectorsOperation implements Mutation<UpsertVectorsInput, UpsertVectorsOutput> {
  /** Bind a validated client. */ constructor(private readonly client: PineconeClient) {}
  /** Return the manifest contract. */ definition() { return UpsertVectorsDefinition; }
  /** The absolute replacement can safely reuse the Dex Call ID. */ idempotencyKey(callId: string): string { return callId; }
  /** Validate, send, and classify one upsert attempt. */
  async invoke(call: Call, input: UpsertVectorsInput): Promise<MutationAttempt<UpsertVectorsOutput>> {
    const vectors = input.vectors;
    if (!vectors || vectors.length < 1 || vectors.length > 1000) return mutationFailure('defect', 'VALIDATION', 'vectors must contain 1 through 1000 items');
    const ids = new Set<string>();
    for (const vector of vectors) {
      if (!vector.id || !vector.values?.length) return mutationFailure('defect', 'VALIDATION', 'each vector needs an ID and values');
      if (ids.has(vector.id)) return mutationFailure('defect', 'VALIDATION', 'vector IDs must be unique within the batch');
      if (vector.values.some(value => !Number.isFinite(value) || !Number.isFinite(Math.fround(value)))) return mutationFailure('defect', 'VALIDATION', 'vector values must be finite float32 numbers');
      ids.add(vector.id);
    }
    const requestBody = {
      ...(input.namespace ? { namespace: input.namespace } : {}),
      vectors: vectors.map(vector => ({
        id: vector.id, values: vector.values!.map(encodeFloat32Number),
        ...(vector.metadata && Object.keys(vector.metadata).length ? { metadata: vector.metadata } : {}),
      })),
    };
    const result = await this.client.exchange(call, 'upsertVectors', '/vectors/upsert', requestBody);
    if ('outcome' in result) {
      if (result.outcome.disposition === 'invalidResponse') return newMutationRetry(result.outcome.failure);
      return mutationOutcome(result.outcome);
    }
    if (!isObject(result.body) || !('upsertedCount' in result.body) || !Number.isInteger(result.body.upsertedCount) || (result.body.upsertedCount as number) < 0 || (result.body.upsertedCount as number) > vectors.length) {
      return newMutationRetry({ kind: 'PROTOCOL', provider: 'pinecone', operation: 'upsertVectors', message: 'provider returned an invalid count' });
    }
    return newMutationBranch('upserted', { upsertedCount: result.body.upsertedCount as number }, {});
  }
}

/** Find nearest vectors in one namespace. */
export class QueryVectorsOperation implements Query<QueryVectorsInput, QueryVectorsOutput> {
  /** Bind a validated client. */ constructor(private readonly client: PineconeClient) {}
  /** Return the manifest contract. */ definition() { return QueryVectorsDefinition; }
  /** Validate, send, and classify one vector query. */
  async invoke(call: Call, input: QueryVectorsInput): Promise<QueryAttempt<QueryVectorsOutput>> {
    if (!input.vector?.length || !Number.isInteger(input.topK) || input.topK < 1 || input.topK > 10_000) return queryFailure('defect', 'VALIDATION', 'vector and topK from 1 through 10000 are required');
    if (input.vector.some(value => !Number.isFinite(value) || !Number.isFinite(Math.fround(value)))) return queryFailure('defect', 'VALIDATION', 'vector values must be finite float32 numbers');
    const requestBody = {
      ...(input.namespace ? { namespace: input.namespace } : {}),
      vector: input.vector.map(encodeFloat32Number), topK: input.topK,
      ...(input.includeMetadata ? { includeMetadata: true } : {}),
    };
    const result = await this.client.exchange(call, 'queryVectors', '/query', requestBody);
    if ('outcome' in result) return queryOutcome(result.outcome);
    if (!isObject(result.body) || !Array.isArray(result.body.matches)) return queryFailure('invalidResponse', 'PROTOCOL', 'provider returned an incomplete response');
    const sourceAwareJSON = JSON as unknown as {
      parse(text: string, reviver: (key: string, value: unknown, context: { source: string }) => unknown): unknown;
      rawJSON(text: string): unknown;
    };
    const data = sourceAwareJSON.parse(Buffer.from(result.rawBody).toString('utf8'), (_key, value, context) =>
      typeof value === 'number' ? sourceAwareJSON.rawJSON(context.source) : value);
    return newQueryBranch('queried', { data }, {});
  }
}

function mutationOutcome(outcome: PineconeExchangeFailure): MutationAttempt<UpsertVectorsOutput> {
  if (outcome.disposition === 'retry') return newMutationRetry(outcome.failure, outcome.retryAfterMs);
  return newMutationBranch(outcome.disposition, emptyUpsert, {}, outcome.failure);
}
function queryOutcome(outcome: PineconeExchangeFailure): QueryAttempt<QueryVectorsOutput> {
  if (outcome.disposition === 'retry') return newQueryRetry(outcome.failure, outcome.retryAfterMs);
  return newQueryBranch(outcome.disposition, emptyQuery, {}, outcome.failure);
}
function mutationFailure(branch: string, kind: Failure['kind'], message: string): MutationAttempt<UpsertVectorsOutput> {
  return newMutationBranch(branch, emptyUpsert, {}, { kind, provider: 'pinecone', operation: 'upsertVectors', message });
}
function queryFailure(branch: string, kind: Failure['kind'], message: string): QueryAttempt<QueryVectorsOutput> {
  return newQueryBranch(branch, emptyQuery, {}, { kind, provider: 'pinecone', operation: 'queryVectors', message });
}
function isObject(value: unknown): value is Record<string, unknown> { return value !== null && typeof value === 'object' && !Array.isArray(value); }
function encodeFloat32Number(value: number): unknown {
  return (JSON as typeof JSON & { rawJSON(text: string): unknown }).rawJSON(formatFloat32(value));
}
function formatFloat32(value: number): string {
  const rounded = Math.fround(value);
  if (Object.is(rounded, -0)) return '-0';
  for (let precision = 1; precision <= 9; precision++) {
    const decimal = Number(rounded.toPrecision(precision));
    if (Math.fround(decimal) === rounded) return decimal.toString();
  }
  return rounded.toString();
}


/** Read selected vector IDs and coordinates. */
export class FetchVectorsOperation implements Query<FetchVectorsInput, FetchedVectors> {
  /** Bind a validated client. */ constructor(private readonly client: PineconeClient) {}
  /** Return the manifest contract. */ definition() { return FetchVectorsDefinition; }

  /** Validate the request and classify the provider reply. */
  async invoke(call: Call, input: FetchVectorsInput): Promise<QueryAttempt<FetchedVectors>> {
    const operation = 'fetchVectors';
    const empty: FetchedVectors = { namespace: '', vectors: [] };
    if (!validVectorIDs(input.ids))
      return vectorQueryFailure(operation, 'defect', empty, 'VALIDATION', 'invalid vector IDs');
    const query = encodeQueryValues({ ids: input.ids, namespace: input.namespace ? [input.namespace] : [] });
    const result = await this.client.exchange(call, operation, '/vectors/fetch?' + query, undefined, 'GET');
    if ('outcome' in result) return classifyQuery(result.outcome, empty);
    const vectors = decodeFetchedVectors(result.body);
    return vectors ? newQueryBranch('fetched', { namespace: input.namespace ?? '', vectors }) :
      vectorQueryFailure(operation, 'invalidResponse', empty, 'PROTOCOL', 'provider returned invalid vector data');
  }
}


/** Read a serverless index ID page. */
export class ListVectorIDsOperation implements Query<ListVectorIDsInput, VectorIDPage> {
  /** Bind a validated client. */ constructor(private readonly client: PineconeClient) {}
  /** Return the manifest contract. */ definition() { return ListVectorIDsDefinition; }

  /** Validate the request and classify the provider reply. */
  async invoke(call: Call, input: ListVectorIDsInput): Promise<QueryAttempt<VectorIDPage>> {
    const operation = 'listVectorIDs';
    const empty: VectorIDPage = { ids: [], nextToken: '' };
    const limit = input.limit ?? 0;
    if (!Number.isSafeInteger(limit) || limit < 0 || limit > 1000 ||
      Buffer.byteLength(input.paginationToken ?? '') > 4096 || input.prefix?.includes(' '))
      return vectorQueryFailure(operation, 'defect', empty, 'VALIDATION', 'vector ID list filters are invalid');
    const query = encodeQueryValues({ limit: limit ? [String(limit)] : [], namespace: input.namespace ? [input.namespace] : [],
      paginationToken: input.paginationToken ? [input.paginationToken] : [], prefix: input.prefix ? [input.prefix] : [] });
    const result = await this.client.exchange(call, operation, '/vectors/list' + (query ? '?' + query : ''), undefined, 'GET');
    if ('outcome' in result) return classifyQuery(result.outcome, empty);
    const page = decodeVectorIDPage(result.body);
    return page ? newQueryBranch('listed', page) :
      vectorQueryFailure(operation, 'invalidResponse', empty, 'PROTOCOL', 'provider returned invalid vector IDs');
  }
}


/** Read the index dimension and vector count. */
export class DescribeIndexStatsOperation implements Query<DescribeIndexStatsInput, IndexStats> {
  /** Bind a validated client. */ constructor(private readonly client: PineconeClient) {}
  /** Return the manifest contract. */ definition() { return DescribeIndexStatsDefinition; }

  /** Validate the request and classify the provider reply. */
  async invoke(call: Call, input: DescribeIndexStatsInput): Promise<QueryAttempt<IndexStats>> {
    const operation = 'describeIndexStats';
    const empty: IndexStats = { dimension: 0, totalVectorCount: 0 };
    if (!isObject(input))
      return vectorQueryFailure(operation, 'defect', empty, 'VALIDATION', 'index stats input must be an object');
    const result = await this.client.exchange(call, operation, '/describe_index_stats', undefined);
    if ('outcome' in result) return classifyQuery(result.outcome, empty);
    const output = decodeIndexStats(result.rawBody);
    return output ? newQueryBranch('described', output) :
      vectorQueryFailure(operation, 'invalidResponse', empty, 'PROTOCOL', 'provider returned invalid index statistics');
  }
}


/** Set vector values or selected metadata. */
export class UpdateVectorOperation implements Mutation<UpdateVectorInput, VectorAction> {
  /** Bind a validated client. */ constructor(private readonly client: PineconeClient) {}
  /** Return the manifest contract. */ definition() { return UpdateVectorDefinition; }
  /** Use the stable Dex call identity. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate the request and classify the provider reply. */
  async invoke(call: Call, input: UpdateVectorInput): Promise<MutationAttempt<VectorAction>> {
    const operation = 'updateVector';
    const metadata = input.setMetadata;
    const hasMetadata = metadata && Object.keys(metadata).length > 0;
    if (!input.id || (!input.values?.length && !hasMetadata) ||
      input.values?.some(value => !Number.isFinite(value) || !Number.isFinite(Math.fround(value))))
      return invalidVectorAction(operation, 'vector ID and valid values or metadata are required');
    const payload = {
      id: input.id, ...(input.namespace ? { namespace: input.namespace } : {}),
      ...(input.values?.length ? { values: input.values.map(encodeFloat32Number) } : {}),
      ...(hasMetadata ? { setMetadata: metadata } : {}),
    };
    return executeVectorAction(this.client, call, operation, '/vectors/update', payload,
      { namespace: input.namespace ?? '', ids: [input.id] }, 'updated');
  }
}


/** Delete selected IDs in a namespace. */
export class DeleteVectorsOperation implements Mutation<DeleteVectorsInput, VectorAction> {
  /** Bind a validated client. */ constructor(private readonly client: PineconeClient) {}
  /** Return the manifest contract. */ definition() { return DeleteVectorsDefinition; }
  /** Use the stable Dex call identity. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate the request and classify the provider reply. */
  async invoke(call: Call, input: DeleteVectorsInput): Promise<MutationAttempt<VectorAction>> {
    const operation = 'deleteVectors';
    if (!validVectorIDs(input.ids)) return invalidVectorAction(operation, 'invalid vector IDs');
    const payload = { ids: input.ids, ...(input.namespace ? { namespace: input.namespace } : {}) };
    return executeVectorAction(this.client, call, operation, '/vectors/delete', payload,
      { namespace: input.namespace ?? '', ids: input.ids }, 'deleted');
  }
}


/** Delete all vectors in an explicitly named namespace. */
export class ClearNamespaceOperation implements Mutation<ClearNamespaceInput, VectorAction> {
  /** Bind a validated client. */ constructor(private readonly client: PineconeClient) {}
  /** Return the manifest contract. */ definition() { return ClearNamespaceDefinition; }
  /** Use the stable Dex call identity. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate the request and classify the provider reply. */
  async invoke(call: Call, input: ClearNamespaceInput): Promise<MutationAttempt<VectorAction>> {
    const operation = 'clearNamespace';
    if (!input.namespace) return invalidVectorAction(operation, 'an explicit namespace is required');
    const payload = { namespace: input.namespace, deleteAll: true };
    return executeVectorAction(this.client, call, operation, '/vectors/delete', payload,
      { namespace: input.namespace }, 'cleared');
  }
}

function decodeFetchedVectors(body: unknown): FetchedVector[] | undefined {
  const vectors = providerField(body, 'vectors');
  if (!isObject(vectors)) return undefined;
  const ordered = Object.entries(vectors).sort(([left], [right]) => Buffer.compare(Buffer.from(left), Buffer.from(right)));
  const output: FetchedVector[] = [];
  for (const [id, vector] of ordered) {
    const values = providerField(vector, 'values');
    if (!id || providerField(vector, 'id') !== id || !Array.isArray(values)) return undefined;
    const coordinates: number[] = [];
    for (const value of values) {
      if (value === null) {
        coordinates.push(0);
      } else if (typeof value === 'number' && Number.isFinite(Math.fround(value))) {
        coordinates.push(Number(formatFloat32(value)));
      } else {
        return undefined;
      }
    }
    output.push({ id, values: coordinates });
  }
  return output;
}

function decodeVectorIDPage(body: unknown): VectorIDPage | undefined {
  const vectors = providerField(body, 'vectors');
  const pagination = providerField(body, 'pagination');
  if (!Array.isArray(vectors) || (pagination != null && !isObject(pagination))) return undefined;
  const next = providerField(pagination, 'next');
  if (next != null && typeof next !== 'string') return undefined;
  const ids: string[] = [];
  for (const vector of vectors) {
    const id = providerField(vector, 'id');
    if (typeof id !== 'string' || !id) return undefined;
    ids.push(id);
  }
  return { ids, nextToken: next ?? '' };
}

function decodeIndexStats(rawBody: Uint8Array): IndexStats | undefined {
  const body: unknown = JSON.parse(Buffer.from(rawBody).toString('utf8'),
    (key: string, value: unknown, context?: { source?: string }) => {
      if (/^(dimension|totalVectorCount)$/iu.test(key) && typeof value === 'number' &&
        !/^-?\d+$/u.test(context?.source ?? '')) return Number.NaN;
      return value;
    });
  if (!isObject(body) || body.dimension == null || body.totalVectorCount == null) return undefined;
  const dimension = providerField(body, 'dimension');
  const totalVectorCount = providerField(body, 'totalvectorcount');
  if (typeof dimension !== 'number' || typeof totalVectorCount !== 'number' ||
    !Number.isSafeInteger(dimension) || dimension < 0 || !Number.isSafeInteger(totalVectorCount) || totalVectorCount < 0)
    return undefined;
  return { dimension, totalVectorCount };
}

function providerField(object: unknown, name: string): unknown {
  if (!isObject(object)) return undefined;
  return Object.entries(object).reverse().find(([key]) => key.toLowerCase() === name)?.[1];
}

function validVectorIDs(ids: readonly string[] | null): ids is readonly string[] {
  return !!ids && ids.length >= 1 && ids.length <= 1000 && ids.every(id => typeof id === 'string' && !!id) &&
    new Set(ids).size === ids.length;
}

function classifyQuery<Output>(outcome: PineconeExchangeFailure, empty: Output): QueryAttempt<Output> {
  if (outcome.disposition === 'retry') return newQueryRetry(outcome.failure, outcome.retryAfterMs);
  return newQueryBranch(outcome.disposition, empty, {}, outcome.failure);
}

function vectorQueryFailure<Output>(
  operation: string, branch: string, empty: Output, kind: Failure['kind'], message: string,
): QueryAttempt<Output> {
  return newQueryBranch(branch, empty, {}, { operation, provider: 'pinecone', kind, message });
}

function invalidVectorAction(operation: string, message: string): MutationAttempt<VectorAction> {
  return newMutationBranch('defect', { namespace: '' }, {}, { operation, provider: 'pinecone', kind: 'VALIDATION', message });
}

async function executeVectorAction(
  client: PineconeClient, call: Call, operation: string, path: string, body: object, output: VectorAction, success: string,
): Promise<MutationAttempt<VectorAction>> {
  const result = await client.exchange(call, operation, path, body);
  if ('outcome' in result) {
    const { disposition, failure, retryAfterMs } = result.outcome;
    if (disposition === 'retry' || disposition === 'invalidResponse') return newMutationRetry(failure, retryAfterMs);
    return newMutationBranch(disposition, { namespace: '' }, {}, failure);
  }
  if (!isObject(result.body) || Object.keys(result.body).length !== 0)
    return newMutationRetry({ operation, provider: 'pinecone', kind: 'PROTOCOL', message: 'provider returned invalid action response' });
  return newMutationBranch(success, output, { idempotencyKey: call.idempotencyKey });
}
