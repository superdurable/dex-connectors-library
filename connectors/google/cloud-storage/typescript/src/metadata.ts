// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash } from 'node:crypto';
import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import {
  CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence, type Fence,
} from '@superdurable/connectors-sdk/singledispatch';
import type { CloudStorageClient, StorageExchange } from './client.js';
import {
  classifyRead, encodeQueryValues, isObject, parseJSON, projectObject, queryBranch,
  validBucket, validGeneration, validObjectName, validText,
} from './operations.js';
import {
  ListBucketsDefinition,
  GetBucketDefinition,
  CreateBucketDefinition,
  UpdateBucketLabelsDefinition,
  DeleteBucketDefinition,
  UpdateObjectMetadataDefinition,
  DeleteObjectDefinition,
} from './generated/definitions.js';
import type {
  Bucket,
  BucketsPage,
  CreateBucketInput,
  DeleteBucketInput,
  DeleteObjectInput,
  DeletedBucket,
  DeletedObject,
  GetBucketInput,
  ListBucketsInput,
  Object as StorageObject,
  UpdateBucketLabelsInput,
  UpdateObjectMetadataInput,
} from './generated/models.js';

const project = /^[A-Za-z0-9][A-Za-z0-9:._-]{0,127}$/;
const projectNumber = /^[1-9][0-9]{0,19}$/;
const labelKey = /^[a-z][a-z0-9_-]{0,62}$/;
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const emptyBucket = (): Bucket => ({ name: '', location: '' });
const emptyPage = (): BucketsPage => ({ buckets: [], nextPageToken: '' });
const emptyObject = (): StorageObject => ({ name: '', generation: '' });
const emptyDeletedBucket = (): DeletedBucket => ({ name: '' });
const emptyDeletedObject = (): DeletedObject => ({ bucket: '', name: '' });


/** List storage buckets in one project. */
export class ListBucketsOperation implements Query<ListBucketsInput, BucketsPage> {
  /** Bind the provider client. */ constructor(private readonly client: CloudStorageClient) {}
  /** Return the generated Query contract. */
  definition(): QueryDefinition { return ListBucketsDefinition; }
  /** Validate inputs and classify the provider reply. */
  async invoke(call: Call, input: ListBucketsInput): Promise<QueryAttempt<BucketsPage>> {
    const operation = 'listBuckets';
    const empty = emptyPage();
    const size = input.pageSize ?? 0;
    const prefix = input.prefix ?? '';
    const cursor = input.pageToken ?? '';
    if (!project.test(input.project) || !Number.isInteger(size) || size < 0 || size > 1000 ||
      !safeText(prefix, 1024) || !safeText(cursor, 4096))
      return queryBranch(operation, 'defect', empty, 'VALIDATION', 'bucket page input is invalid');
    const limit = size || 100;
    const params: Record<string, string[]> = { project: [input.project], maxResults: [String(limit)] };
    if (prefix) params.prefix = [prefix];
    if (cursor) params.pageToken = [cursor];
    const response = await this.client.request(call, '/storage/v1/b?' + encodeQueryValues(params));
    const failed = classifyRead(operation, response, empty);
    if (failed) return failed;
    const page = bucketPage(response.body, limit);
    return page ? newQueryBranch('listed', page) :
      queryBranch(operation, 'invalidResponse', empty, 'PROTOCOL', 'Google returned an invalid bucket page');
  }
}


/** Read one bucket's identity and location. */
export class GetBucketOperation implements Query<GetBucketInput, Bucket> {
  /** Bind the provider client. */ constructor(private readonly client: CloudStorageClient) {}
  /** Return the generated Query contract. */
  definition(): QueryDefinition { return GetBucketDefinition; }
  /** Validate inputs and classify the provider reply. */
  async invoke(call: Call, input: GetBucketInput): Promise<QueryAttempt<Bucket>> {
    const operation = 'getBucket';
    const empty = emptyBucket();
    if (!validBucket(input.name)) return queryBranch(operation, 'defect', empty, 'VALIDATION', 'bucket name is invalid');
    const response = await this.client.request(call, bucketPath(input.name));
    if (response.status === 404 && !response.error)
      return queryBranch(operation, 'notFound', empty, 'PROVIDER_REJECTION', 'bucket was not found');
    const failed = classifyRead(operation, response, empty);
    if (failed) return failed;
    const value = bucket(parseJSON(response.body));
    return value && value.name === input.name && value.location ? newQueryBranch('found', value) :
      queryBranch(operation, 'invalidResponse', empty, 'PROTOCOL', 'Google returned invalid bucket metadata');
  }
}


/** Create a uniquely named bucket. */
export class CreateBucketOperation implements Mutation<CreateBucketInput, Bucket> {
  /** Bind the provider client. */ constructor(private readonly client: CloudStorageClient) {}
  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return CreateBucketDefinition; }
  /** Use the stable Dex call identity. */
  idempotencyKey(callId: string): string { return callId; }
  /** Validate inputs and classify the provider reply. */
  async invoke(call: Call, input: CreateBucketInput): Promise<MutationAttempt<Bucket>> {
    if (!projectNumber.test(input.projectNumber) || !validBucket(input.name) || !wellFormedText(input.location ?? '', 63))
      return writeBranch('createBucket', emptyBucket(), 'defect', 'VALIDATION', 'bucket creation input is invalid');
    const definition = this.definition();
    const cap = call.maxSendsOverride ?? definitionMaxSends(definition);
    let fence: Fence;
    try { fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends: cap }); }
    catch { return writeBranch('createBucket', emptyBucket(), 'defect', 'LOCAL_DEFECT', 'bucket dispatch fence failed'); }
    const marker = createHash('sha256').update(call.id).digest('hex').slice(0, 32);
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return createRetry('bucket dispatch checkpoint is unreadable');
    if (decision.kind === 'readBackRequired' || decision.kind === 'readBackThenResendAllowed') {
      const recovered = await readBack(this.client, call, input, marker);
      if (recovered.bucket) return newMutationBranch('created', recovered.bucket);
      if (decision.kind === 'readBackRequired') return uncertain();
      if (recovered.inconclusive) return createRetry('bucket creation cannot yet be confirmed');
    }
    const path = '/storage/v1/b?' + encodeQueryValues({ project: [input.projectNumber] });
    const body = jsonBody({ name: input.name, ...(input.location ? { location: input.location } : {}),
      labels: { dex_request_id: marker } });
    let response: StorageExchange;
    try { response = await fence.dispatch(signal => this.client.request(call, path, {
      method: 'POST', contentType: 'application/json', body, signal,
    })); }
    catch (error) {
      if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError ||
        error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError))
        return createRetry('bucket creation was not dispatched');
      throw error;
    }
    return resolveCreate(this.client, call, input, marker, fence, decision.priorSendUpperBound ?? 0, cap, response);
  }
}


/** Update the labels on a bucket. */
export class UpdateBucketLabelsOperation implements Mutation<UpdateBucketLabelsInput, Bucket> {
  /** Bind the provider client. */ constructor(private readonly client: CloudStorageClient) {}
  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return UpdateBucketLabelsDefinition; }
  /** Use the stable Dex call identity. */
  idempotencyKey(callId: string): string { return callId; }
  /** Validate inputs and classify the provider reply. */
  async invoke(call: Call, input: UpdateBucketLabelsInput): Promise<MutationAttempt<Bucket>> {
    const operation = 'updateBucketLabels';
    const empty = emptyBucket();
    const labels = input.labels ?? {};
    const entries = Object.entries(labels);
    if (!validBucket(input.name) || !entries.length || entries.length > 64 ||
      entries.some(([key, value]) => !labelKey.test(key) || !wellFormedText(value, 63)))
      return writeBranch(operation, empty, 'defect', 'VALIDATION', 'bucket labels input is invalid');
    const response = await this.client.request(call, bucketPath(input.name), {
      method: 'PATCH', contentType: 'application/json', body: jsonBody({ labels }),
    });
    const failed = patchFailure(operation, empty, response);
    if (failed) return failed;
    const document = parseJSON(response.body);
    const value = bucket(document);
    if (!value || !isObject(document) || value.name !== input.name || !value.location || !matchingMap(document.labels, labels))
      return writeRetry(operation, 'PROTOCOL', 'Google returned invalid bucket metadata');
    return newMutationBranch('updated', value);
  }
}


/** Delete an empty bucket. */
export class DeleteBucketOperation implements Mutation<DeleteBucketInput, DeletedBucket> {
  /** Bind the provider client. */ constructor(private readonly client: CloudStorageClient) {}
  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return DeleteBucketDefinition; }
  /** Use the stable Dex call identity. */
  idempotencyKey(callId: string): string { return callId; }
  /** Validate inputs and classify the provider reply. */
  async invoke(call: Call, input: DeleteBucketInput): Promise<MutationAttempt<DeletedBucket>> {
    const operation = 'deleteBucket';
    const empty = emptyDeletedBucket();
    if (!validBucket(input.name)) return writeBranch(operation, empty, 'defect', 'VALIDATION', 'bucket name is invalid');
    const response = await this.client.request(call, bucketPath(input.name), { method: 'DELETE' });
    return deleteResult(operation, empty, { name: input.name }, response);
  }
}


/** Update an object's content type or metadata. */
export class UpdateObjectMetadataOperation implements Mutation<UpdateObjectMetadataInput, StorageObject> {
  /** Bind the provider client. */ constructor(private readonly client: CloudStorageClient) {}
  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return UpdateObjectMetadataDefinition; }
  /** Use the stable Dex call identity. */
  idempotencyKey(callId: string): string { return callId; }
  /** Validate inputs and classify the provider reply. */
  async invoke(call: Call, input: UpdateObjectMetadataInput): Promise<MutationAttempt<StorageObject>> {
    const operation = 'updateObjectMetadata';
    const empty = emptyObject();
    const entries = Object.entries(input.metadata ?? {});
    if (!validBucket(input.bucket) || !safeObjectName(input.name) || (!input.contentType && !entries.length) ||
      entries.length > 128 || (input.contentType && !validMediaType(input.contentType)) ||
      entries.some(([key, value]) => !key || !safeText(key, 128) || !safeText(value, 1024)))
      return writeBranch(operation, empty, 'defect', 'VALIDATION', 'object metadata input is invalid');
    const body = jsonBody({
      ...(input.contentType ? { contentType: input.contentType } : {}),
      ...(entries.length ? { metadata: input.metadata } : {}),
    });
    const response = await this.client.request(call, objectPath(input.bucket, input.name), {
      method: 'PATCH', contentType: 'application/json', body,
    });
    const failed = patchFailure(operation, empty, response);
    if (failed) return failed;
    const document = parseJSON(response.body);
    const value = projectObject(document, input.name);
    if (!value || !isObject(document) || (document.contentType != null && typeof document.contentType !== 'string') ||
      stringMap(document.metadata) === undefined || (input.contentType && document.contentType !== input.contentType) ||
      (input.metadata != null && !matchingMap(document.metadata, input.metadata)))
      return writeRetry(operation, 'PROTOCOL', 'Google returned invalid object metadata');
    return newMutationBranch('updated', value);
  }
}


/** Delete an object or the selected generation. */
export class DeleteObjectOperation implements Mutation<DeleteObjectInput, DeletedObject> {
  /** Bind the provider client. */ constructor(private readonly client: CloudStorageClient) {}
  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return DeleteObjectDefinition; }
  /** Use the stable Dex call identity. */
  idempotencyKey(callId: string): string { return callId; }
  /** Validate inputs and classify the provider reply. */
  async invoke(call: Call, input: DeleteObjectInput): Promise<MutationAttempt<DeletedObject>> {
    const operation = 'deleteObject';
    const empty = emptyDeletedObject();
    if (!validBucket(input.bucket) || !safeObjectName(input.name) || (input.generation && !validGeneration(input.generation)))
      return writeBranch(operation, empty, 'defect', 'VALIDATION', 'object deletion input is invalid');
    const path = objectPath(input.bucket, input.name) + (input.generation ?
      '?' + encodeQueryValues({ generation: [input.generation] }) : '');
    const response = await this.client.request(call, path, { method: 'DELETE' });
    return deleteResult(operation, empty, { bucket: input.bucket, name: input.name }, response);
  }
}

function bucketPage(body: Uint8Array, limit: number): BucketsPage | undefined {
  const parsed = parseJSON(body);
  const document = parsed === null ? {} : parsed;
  if (!isObject(document)) return undefined;
  const items = document.items ?? [];
  const cursor = document.nextPageToken ?? '';
  if (!Array.isArray(items) || items.length > limit || !safeText(cursor, 4096)) return undefined;
  const buckets: Bucket[] = [];
  for (const entry of items) {
    const value = bucket(entry);
    if (!value || !validBucket(value.name) || !value.location) return undefined;
    buckets.push(value);
  }
  return { buckets, nextPageToken: cursor };
}

function bucket(value: unknown): Bucket | undefined {
  if (!isObject(value)) return undefined;
  const { name = '', location = '', projectNumber = '' } = value;
  if (!(name == null || typeof name === 'string') || !(location == null || typeof location === 'string') ||
    !(projectNumber == null || typeof projectNumber === 'string')) return undefined;
  return { name: name ?? '', location: location ?? '', ...(projectNumber ? { projectNumber } : {}) };
}

function stringMap(value: unknown): Map<string, string> | undefined {
  if (value == null) return new Map();
  if (!isObject(value)) return undefined;
  const entries = new Map<string, string>();
  for (const [key, entry] of Object.entries(value)) {
    if (entry != null && typeof entry !== 'string') return undefined;
    entries.set(key, entry ?? '');
  }
  return entries;
}

function matchingMap(value: unknown, expected: Record<string, string>): boolean {
  const decoded = stringMap(value);
  const entries = Object.entries(expected);
  return decoded !== undefined && decoded.size === entries.length && entries.every(([key, entry]) => decoded.get(key) === entry);
}

function wellFormedText(value: string, maximum: number): boolean {
  return Buffer.byteLength(value) <= maximum && Buffer.from(value).toString() === value;
}

function safeText(value: unknown, maximum: number): value is string {
  return validText(value, maximum) && wellFormedText(value, maximum);
}

function safeObjectName(value: unknown): value is string {
  return validObjectName(value) && wellFormedText(value, 1024);
}

const mediaToken = "[!#$%&'*+.^_\\x60|~0-9A-Za-z-]+";
const mediaType = new RegExp(
  '^[ \\t]*' + mediaToken + '(?:/' + mediaToken + ')?[ \\t]*' +
  '(?:;[ \\t]*' + mediaToken + '[ \\t]*=[ \\t]*(?:' + mediaToken + '|"(?:[^"\\\\]|\\\\.)*")[ \\t]*)*;?[ \\t]*$',
);

function validMediaType(value: string): boolean {
  return !/[\r\n]/.test(value) && mediaType.test(value);
}

function jsonBody(body: object): Uint8Array { return Buffer.from(JSON.stringify(body)); }

function bucketPath(name: string): string { return '/storage/v1/b/' + name; }

function objectPath(bucketName: string, name: string): string {
  const segment = encodeURIComponent(name).replace(/[!'()*]/g, character =>
    '%' + character.charCodeAt(0).toString(16).toUpperCase(),
  ).replace(/%(?:3A|40|26|3D|2B|24)/g, encoded => String.fromCharCode(parseInt(encoded.slice(1), 16)));
  return bucketPath(bucketName) + '/o/' + segment;
}

function definiteRefusal(response: StorageExchange): boolean {
  if (!refusalStatuses.has(response.status)) return false;
  try {
    // Preserve integer spelling and distinguish numeric codes from strings.
    const numericCode = Symbol('numeric code');
    const body: unknown = JSON.parse(Buffer.from(response.body).toString(), (key: string, value: unknown, ctx?: { source?: string }) =>
      key === 'code' && typeof value === 'number' ? { [numericCode]: ctx?.source } : value);
    return isObject(body) && body.id == null && body.name == null && isObject(body.error) &&
      isObject(body.error.code) && numericCode in body.error.code &&
      body.error.code[numericCode] === String(response.status) && typeof body.error.message === 'string' && !!body.error.message;
  } catch { return false; }
}

function failure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { kind, provider: 'google-cloud-storage', operation, message };
}

function writeBranch<Output>(operation: string, empty: Output, branch: string, kind: Failure['kind'], message: string): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, {}, failure(operation, kind, message));
}

function writeRetry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind, message), delay);
}

function credentialFailure<Output>(operation: string, empty: Output, response: StorageExchange): MutationAttempt<Output> {
  return response.status ? writeRetry(operation, 'AVAILABILITY', 'Google write response cannot be confirmed') :
    writeBranch(operation, empty, 'defect', 'AUTHENTICATION', 'connection credentials are unavailable or invalid');
}

function patchFailure<Output>(operation: string, empty: Output, response: StorageExchange): MutationAttempt<Output> | undefined {
  if (response.error === 'credential') return credentialFailure(operation, empty, response);
  if (response.error || response.status === 429 || response.status >= 500)
    return writeRetry(operation, 'AVAILABILITY', 'Google patch is temporarily unavailable', response.retryAfterMs);
  if (response.status === 200) return undefined;
  if (!definiteRefusal(response)) return writeRetry(operation, 'AVAILABILITY', 'Google response does not prove refusal', response.retryAfterMs);
  if (response.status === 404) return writeBranch(operation, empty, 'notFound', 'PROVIDER_REJECTION', 'resource was not found');
  return writeBranch(operation, empty, 'providerRejected', 'PROVIDER_REJECTION', `Google rejected HTTP ${response.status}`);
}

function deleteResult<Output>(operation: string, empty: Output, deleted: Output, response: StorageExchange): MutationAttempt<Output> {
  if (response.error === 'credential') return credentialFailure(operation, empty, response);
  if (response.error) return writeRetry(operation, 'TRANSPORT', 'Google deletion request failed');
  if (response.status === 204 || (response.status === 404 && definiteRefusal(response)))
    return newMutationBranch('deleted', deleted);
  if (response.status === 429) return writeRetry(operation, 'RATE_LIMIT', 'Google rate limited the deletion', response.retryAfterMs);
  if (response.status === 408 || response.status >= 500)
    return writeRetry(operation, 'AVAILABILITY', 'Google deletion is temporarily unavailable', response.retryAfterMs);
  if (!definiteRefusal(response)) return writeRetry(operation, 'AVAILABILITY', 'Google deletion response does not prove refusal', response.retryAfterMs);
  return writeBranch(operation, empty, 'providerRejected', 'PROVIDER_REJECTION', `Google rejected HTTP ${response.status}`);
}

async function resolveCreate(
  client: CloudStorageClient, call: Call, input: CreateBucketInput, marker: string, fence: Fence,
  prior: number, cap: number, response: StorageExchange,
): Promise<MutationAttempt<Bucket>> {
  const atCap = prior + 1 >= cap;
  if (response.error === 'credential') {
    if (prior || response.status) return atCap ? uncertain() : createRetry('credentials became unavailable after a possible send');
    if (!await recordResend(fence)) return createRetry('credential failure could not be checkpointed');
    return credentialFailure('createBucket', emptyBucket(), response);
  }
  if (response.status === 429 || response.status === 503) {
    if (!await recordResend(fence)) return createRetry('bucket retry could not be checkpointed');
    return writeRetry('createBucket', 'RATE_LIMIT', 'Google deferred bucket creation', response.retryAfterMs);
  }
  if (response.status === 409) {
    const recovered = await readBack(client, call, input, marker);
    if (recovered.bucket) return newMutationBranch('created', recovered.bucket);
    return atCap ? uncertain() : createRetry('bucket creation cannot be confirmed after conflict', response.retryAfterMs);
  }
  if (response.error || response.status === 408 || response.status >= 500)
    return atCap ? uncertain() : createRetry('bucket creation outcome is unknown', response.retryAfterMs);
  if (response.status !== 200 && response.status !== 201) {
    if (!definiteRefusal(response) || prior)
      return atCap ? uncertain() : createRetry('bucket response does not prove refusal', response.retryAfterMs);
    if (!await recordResend(fence)) return createRetry('bucket refusal checkpoint is unavailable');
    return writeBranch('createBucket', emptyBucket(), 'providerRejected', 'PROVIDER_REJECTION', `Google rejected HTTP ${response.status}`);
  }
  const confirmed = confirmBucket(response.body, input, marker).bucket;
  if (confirmed) return newMutationBranch('created', confirmed);
  return atCap ? uncertain() : writeRetry('createBucket', 'PROTOCOL', 'Google returned invalid bucket creation metadata');
}

async function recordResend(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); }
  catch (error) {
    if (error instanceof CheckpointError) return false;
    throw error;
  }
  return true;
}

function createRetry(message: string, delay = 0): MutationAttempt<Bucket> {
  return writeRetry('createBucket', 'AVAILABILITY', message, delay);
}

function uncertain(): MutationAttempt<Bucket> {
  return newMutationUncertain(emptyBucket(), failure('createBucket', 'TRANSPORT', 'bucket creation could not be confirmed after the send cap'));
}

interface Reconciliation { bucket?: Bucket; inconclusive?: true }

async function readBack(client: CloudStorageClient, call: Call, input: CreateBucketInput, marker: string): Promise<Reconciliation> {
  const response = await client.request(call, bucketPath(input.name));
  if (response.status === 404 && !response.error) return {};
  if (response.status !== 200 || response.error) return { inconclusive: true };
  return confirmBucket(response.body, input, marker);
}

function confirmBucket(body: Uint8Array, input: CreateBucketInput, marker: string): Reconciliation {
  const document = parseJSON(body);
  const value = bucket(document);
  if (!value || value.name !== input.name || !isObject(document)) return { inconclusive: true };
  const labels = stringMap(document.labels);
  if (!labels) return { inconclusive: true };
  return value.projectNumber === input.projectNumber && labels.get('dex_request_id') === marker ? { bucket: value } : {};
}
