// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { MIMEType } from 'node:util';
import {
  definitionMaxSends, newMutationUncertain, newMutationBranch, newMutationRetry, newQueryBranch, newQueryRetry,
  type Call, type Failure, type FailureKind, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition, type ReceiptDraft,
} from '@superdurable/connectors-sdk';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence } from '@superdurable/connectors-sdk/singledispatch';
import { XMLParser, XMLValidator } from 'fast-xml-parser';
import { containsCredential, escapeS3Path, header, safeHeader, validateBucket, validateKey,
  type S3Client, type S3Request, type S3Response, type S3Session } from './client.js';
import * as definitions from './generated/definitions.js';
import { decodeSignedInteger } from './generated/models.js';
import type * as models from './generated/models.js';
import { classify, decodeListPage, decodeMetadata, errorCode, parseDate } from './operations.js';

const xmlParser = new XMLParser({ ignoreAttributes: true, parseTagValue: false, processEntities: true, removeNSPrefix: true });
const credentialMessage = 'S3 connection credentials are unavailable';
const transientCredentialMessage = 'S3 connection credentials are temporarily unavailable; nothing was sent';
type Decoder<T> = (response: S3Response, session: S3Session, receipt: ReceiptDraft) => QueryAttempt<T>;

abstract class S3Query<Input, Output> implements Query<Input, Output> {
  protected abstract readonly contract: QueryDefinition;
  /** Bind the provider client. */
  constructor(protected readonly client: S3Client) {}
  /** Return the generated Query contract. */
  definition(): QueryDefinition { return this.contract; }
  /** Execute the operation against the connected S3 endpoint. */
  abstract invoke(call: Call, input: Input): Promise<QueryAttempt<Output>>;
}

abstract class S3Mutation<Input, Output> implements Mutation<Input, Output> {
  protected abstract readonly contract: MutationDefinition;
  /** Bind the provider client. */
  constructor(protected readonly client: S3Client) {}
  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return this.contract; }
  /** Return the stable invocation key shared by retries. */
  idempotencyKey(callID: string): string { return callID; }
  /** Execute the operation against the connected S3 endpoint. */
  abstract invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;
}

/** List one page of buckets owned by the connected account. */
export class ListBucketsOperation extends S3Query<models.ListBucketsInput, models.ListBucketsOutput> {
  protected readonly contract = definitions.ListBucketsDefinition;
  /** Return names, creation dates, and available Regions. */
  async invoke(call: Call, input: models.ListBucketsInput): Promise<QueryAttempt<models.ListBucketsOutput>> {
    const empty: models.ListBucketsOutput = { buckets: [] };
    const count = input.maxBuckets || 100;
    if (!Number.isInteger(count) || count < 1 || count > 10_000 ||
      Buffer.byteLength(input.prefix ?? '') > 63 || Buffer.byteLength(input.continuationToken ?? '') > 1024)
      return newQueryBranch('defect', empty, {}, failure(call, 'VALIDATION', 'bucket listing parameters are invalid'));
    const query = { 'max-buckets': String(count), ...(input.prefix ? { prefix: input.prefix } : {}),
      ...(input.continuationToken ? { 'continuation-token': input.continuationToken } : {}) };

    return read(this.client, call, empty, empty, { method: 'GET', bucket: '', query }, 'bucket listing', (response, session, receipt) => {
      if (response.isTooLarge) return newQueryBranch('invalidResponse', empty, {},
        failure(call, 'RESPONSE_TOO_LARGE', 'S3 bucket list exceeds maxResponseBytes'));
      try {
        return newQueryBranch('listed', bucketPage(bodyText(response, session), count), receipt);
      } catch {
        return newQueryBranch('invalidResponse', empty, {}, failure(call, 'PROTOCOL', 'S3 returned an invalid bucket list'));
      }
    });
  }
}

/** List one page of immediate child prefixes. */
export class ListFoldersOperation extends S3Query<models.ListFoldersInput, models.ListFoldersOutput> {
  protected readonly contract = definitions.ListFoldersDefinition;
  /** Return complete child prefixes with the continuation token. */
  async invoke(call: Call, input: models.ListFoldersInput): Promise<QueryAttempt<models.ListFoldersOutput>> {
    const empty: models.ListFoldersOutput = { bucket: '', isTruncated: false };
    const prefix = input.parentPrefix ?? '';
    const token = input.continuationToken ?? '';
    const count = input.maxKeys || this.client.listPageSize;
    let bucket: string;
    try {
      bucket = this.client.bucket(input.bucket);
      validateKey(prefix, 'parentPrefix', true);
      if (prefix && !prefix.endsWith('/')) throw new TypeError('parentPrefix must end with a slash');
      if (Buffer.byteLength(token) > 4096 || !/^[!-~]*(?![\s\S])/.test(token)) throw new TypeError('continuation token is invalid');
      if (!Number.isInteger(count) || count < 1 || count > 1000) throw new TypeError('maxKeys must be 1 to 1000');
    } catch (error) { return newQueryBranch('defect', empty, {}, failure(call, 'VALIDATION', inputError(error))); }
    const identity: models.ListFoldersOutput = { bucket, isTruncated: false, ...(prefix ? { parentPrefix: prefix } : {}) };
    const query = { ...folderQuery(prefix, count), delimiter: '/', ...(token ? { 'continuation-token': token } : {}) };
    return read(this.client, call, empty, identity, { method: 'GET', bucket, query }, 'folder listing', (response, session, receipt) => {
      if (response.isTooLarge) return newQueryBranch('invalidResponse', identity, receipt,
        failure(call, 'RESPONSE_TOO_LARGE', 'S3 folder list exceeds maxResponseBytes'));
      let page: models.ListObjectsOutput;
      try { page = decodeListPage(bodyText(response, session), bucket, prefix, '/'); }
      catch { return newQueryBranch('invalidResponse', identity, receipt, failure(call, 'PROTOCOL', 'S3 returned an invalid folder list')); }
      const folders = page.commonPrefixes ?? [];
      const value = { ...identity, isTruncated: page.isTruncated, ...(folders.length ? { folders } : {}),
        ...(page.nextContinuationToken ? { nextContinuationToken: page.nextContinuationToken } : {}) };
      if (folders.some(folder => !folder.startsWith(prefix) || !folder.endsWith('/')))
        return newQueryBranch('invalidResponse', value, receipt, failure(call, 'PROTOCOL', 'S3 returned a folder outside the parent prefix'));
      if (!folders.length && !page.isTruncated)
        return newQueryBranch('notFound', value, receipt, failure(call, 'NOT_FOUND', 'no child folder matched the parent prefix'));
      return newQueryBranch('listed', value, receipt);
    });
  }
}

/** Read one complete object as base64 without treating it as text. */
export class GetObjectBytesOperation extends S3Query<models.GetObjectBytesInput, models.ObjectBytes> {
  protected readonly contract = definitions.GetObjectBytesDefinition;
  /** Return bounded bytes and selected metadata. */
  async invoke(call: Call, input: models.GetObjectBytesInput): Promise<QueryAttempt<models.ObjectBytes>> {
    const empty: models.ObjectBytes = { bucket: '', key: '', sizeBytes: 0 };
    let bucket: string;
    try {
      bucket = this.client.bucket(input.bucket);
      validateKey(input.key);
    } catch (error) { return newQueryBranch('defect', empty, {}, failure(call, 'VALIDATION', inputError(error))); }
    const identity: models.ObjectBytes = { bucket, key: input.key, sizeBytes: 0 };
    const maxBytes = this.client.maxResponseBytes;
    return read(this.client, call, empty, identity, { method: 'GET', bucket, key: input.key, maxBytes },
      'object bytes read', (response, session, receipt) => {
        const value = objectHeaders(response, session, identity);
        const length = contentLength(header(response, 'content-length'));
        const oversized = length !== undefined && length > BigInt(maxBytes);
        if (response.isTooLarge || oversized || response.body.length > maxBytes) {
          if (oversized) value.sizeBytes = exactLength(length);
          return newQueryBranch('tooLarge', value, receipt, failure(call, 'RESPONSE_TOO_LARGE', 'object exceeds maxResponseBytes'));
        }
        if (length !== undefined && length !== BigInt(response.body.length))
          return newQueryBranch('invalidResponse', value, receipt, failure(call, 'PROTOCOL', 'S3 returned an incomplete object'));
        const body = Buffer.from(response.body);
        if ([session.secretAccessKey, session.sessionToken].some(secret => secret && body.includes(secret)))
          return newQueryBranch('invalidResponse', value, receipt, failure(call, 'PROTOCOL', 'object contains connection credentials'));
        return newQueryBranch('read', { ...value, sizeBytes: body.length, ...(body.length ? { bytes: body.toString('base64') } : {}) }, receipt);
      });
  }
}

/** Delete one empty S3 bucket. */
export class DeleteBucketOperation extends S3Mutation<models.DeleteBucketInput, models.DeletedBucket> {
  protected readonly contract = definitions.DeleteBucketDefinition;
  /** Treat an explicit NoSuchBucket response as an absent bucket. */
  async invoke(call: Call, input: models.DeleteBucketInput): Promise<MutationAttempt<models.DeletedBucket>> {
    const empty = { bucket: '' };
    let bucket: string;
    try { bucket = this.client.bucket(input.bucket); }
    catch (error) { return defect(call, empty, inputError(error)); }
    return write(this.client, call, empty, { bucket }, { method: 'DELETE', bucket }, 'bucket deletion', 'deleted', true);
  }
}

/** Create the empty object that marks a folder prefix. */
export class CreateFolderOperation extends S3Mutation<models.CreateFolderInput, models.CreatedFolder> {
  protected readonly contract = definitions.CreateFolderDefinition;
  /** Store an empty marker under the slash-terminated prefix. */
  async invoke(call: Call, input: models.CreateFolderInput): Promise<MutationAttempt<models.CreatedFolder>> {
    const empty = { bucket: '', prefix: '' };
    let bucket: string;
    let prefix: string;
    try { [bucket, prefix] = folderLocation(this.client, input.bucket, input.prefix); }
    catch (error) { return defect(call, empty, inputError(error)); }
    const request: S3Request = { method: 'PUT', bucket, key: prefix,
      headers: { 'content-type': 'application/x-directory' }, body: new Uint8Array() };
    return write(this.client, call, empty, { bucket, prefix }, request, 'folder marker write', 'created');
  }
}

/** Delete the current S3 object at one exact location. */
export class DeleteObjectOperation extends S3Mutation<models.DeleteObjectInput, models.DeletedObject> {
  protected readonly contract = definitions.DeleteObjectDefinition;
  /** Return the bucket and key acknowledged by S3. */
  async invoke(call: Call, input: models.DeleteObjectInput): Promise<MutationAttempt<models.DeletedObject>> {
    const empty = { bucket: '', key: '' };
    let bucket: string;
    try {
      bucket = this.client.bucket(input.bucket);
      validateKey(input.key);
    } catch (error) { return defect(call, empty, inputError(error)); }
    return write(this.client, call, empty, { bucket, key: input.key },
      { method: 'DELETE', bucket, key: input.key }, 'object deletion', 'deleted');
  }
}

/** Delete current S3 objects beneath one slash-terminated folder prefix. */
export class DeleteFolderOperation extends S3Mutation<models.DeleteFolderInput, models.DeletedFolder> {
  protected readonly contract = definitions.DeleteFolderDefinition;
  /** Re-list after each batch so retries converge on current provider state. */
  async invoke(call: Call, input: models.DeleteFolderInput): Promise<MutationAttempt<models.DeletedFolder>> {
    const empty = { bucket: '', prefix: '' };
    let bucket: string;
    let prefix: string;
    try { [bucket, prefix] = folderLocation(this.client, input.bucket, input.prefix); }
    catch (error) { return defect(call, empty, inputError(error)); }
    const session = await this.client.resolveSession(call);
    if (session === null) return newMutationRetry(failure(call, 'AVAILABILITY', transientCredentialMessage));
    if (!session) return newMutationBranch('defect', empty, {}, failure(call, 'AUTHENTICATION', credentialMessage));
    const signal = AbortSignal.any([call.context.cancellationSignal, AbortSignal.timeout(12_000)]);
    return this.deletePages(call, session, signal, bucket, prefix);
  }

  private async deletePages(call: Call, session: S3Session, signal: AbortSignal, bucket: string,
    prefix: string): Promise<MutationAttempt<models.DeletedFolder>> {
    const value = { bucket, prefix };
    let hasDeleted = false;
    while (!signal.aborted) {
      let response: S3Response;
      try { response = await this.client.exchange(call, session, { method: 'GET', bucket, query: folderQuery(prefix, 100) }, signal); }
      catch { return newMutationRetry(transportFailure(call, 'folder listing')); }
      const receipt = this.client.receipt(call, response, bucket, prefix);
      if (!isSuccess(response)) return writeFailure(this.client, call, response, session, value, receipt, 'folder listing', false);
      let page: models.ListObjectsOutput;
      try {
        if (response.isTooLarge) throw new TypeError('S3 folder listing exceeds configured size');
        page = decodeListPage(bodyText(response, session), bucket, prefix, '/');
        if (!page.objects?.length && page.isTruncated) throw new TypeError('S3 folder listing is incomplete');
        for (const object of page.objects ?? []) {
          if (!object.key.startsWith(prefix)) throw new TypeError('S3 returned an object outside the folder prefix');
          validateKey(object.key);
        }
      } catch {
        const error = failure(call, 'PROTOCOL', 'S3 returned an invalid folder listing');
        return !hasDeleted && (call.context.attempt ?? 1) === 1 ?
          newMutationBranch('invalidResponse', value, receipt, error) : newMutationRetry(error);
      }
      if (!page.objects?.length) return newMutationBranch('deleted', value, receipt);
      for (const object of page.objects) {
        let deleted: S3Response;
        try {
          deleted = await this.client.exchange(call, session, { method: 'DELETE', bucket, key: object.key }, signal);
        } catch { return newMutationRetry(transportFailure(call, 'folder object deletion')); }
        if (!isSuccess(deleted)) return writeFailure(this.client, call, deleted, session, value,
          this.client.receipt(call, deleted, bucket, object.key), 'folder object deletion', true);
        hasDeleted = true;
      }
    }
    return newMutationRetry(transportFailure(call, 'folder deletion'));
  }
}

async function read<T>(client: S3Client, call: Call, empty: T, identity: T, request: S3Request,
  subject: string, decode: Decoder<T>): Promise<QueryAttempt<T>> {
  const session = await client.resolveSession(call);
  if (session === null) return newQueryRetry(failure(call, 'AVAILABILITY', transientCredentialMessage));
  if (!session) return newQueryBranch('defect', empty, {}, failure(call, 'AUTHENTICATION', credentialMessage));
  let response: S3Response;
  try { response = await client.exchange(call, session, request); }
  catch { return newQueryRetry(transportFailure(call, subject)); }
  const receipt = client.receipt(call, response, request.bucket, request.key);
  if (isSuccess(response)) return decode(response, session, receipt);
  const result = classify(call.operation.operationId, subject, response, session, request.key !== undefined, client.currentTime());
  if (result.retry) return newQueryRetry(result.failure, result.retryAfterMs);
  return newQueryBranch(result.notFound ? 'notFound' : 'providerRejected', identity, receipt, result.failure);
}

async function write<T>(client: S3Client, call: Call, empty: T, value: T, request: S3Request,
  subject: string, branch: string, absentBucket = false): Promise<MutationAttempt<T>> {
  const session = await client.resolveSession(call);
  if (session === null) return newMutationRetry(failure(call, 'AVAILABILITY', transientCredentialMessage));
  if (!session) return newMutationBranch('defect', empty, {}, failure(call, 'AUTHENTICATION', credentialMessage));
  let response: S3Response;
  try { response = await client.exchange(call, session, request); }
  catch { return newMutationRetry(transportFailure(call, subject)); }
  const receipt = client.receipt(call, response, request.bucket, request.key);
  if (isSuccess(response) || (absentBucket && response.status === 404 && errorCode(response.body, session) === 'NoSuchBucket'))
    return newMutationBranch(branch, value, receipt);
  return writeFailure(client, call, response, session, value, receipt, subject, request.key !== undefined);
}

function writeFailure<T>(client: S3Client, call: Call, response: S3Response, session: S3Session, value: T,
  receipt: ReceiptDraft, subject: string, isObject: boolean): MutationAttempt<T> {
  const result = classify(call.operation.operationId, subject, response, session, isObject, client.currentTime());
  if (result.retry || (call.context.attempt ?? 1) > 1 || !definiteRefusal(response, session))
    return newMutationRetry(result.failure, result.retryAfterMs);
  return newMutationBranch('providerRejected', value, receipt, result.failure);
}

function definiteRefusal(response: S3Response, session: S3Session): boolean {
  const code = errorCode(response.body, session);
  if ([400, 401, 403, 404, 411, 413, 414, 415, 422].includes(response.status)) return Boolean(code);
  return code === new Map([[301, 'PermanentRedirect'], [409, 'BucketNotEmpty'], [501, 'NotImplemented']]).get(response.status);
}

function folderLocation(client: S3Client, bucket: string | undefined, value: string): [string, string] {
  if (!value) throw new TypeError('folder prefix is required');
  const prefix = value.endsWith('/') ? value : value + '/';
  validateKey(prefix);
  return [client.bucket(bucket), prefix];
}

function folderQuery(prefix: string, maxKeys: number): Record<string, string> {
  return { 'list-type': '2', 'encoding-type': 'url', 'max-keys': String(maxKeys), ...(prefix ? { prefix } : {}) };
}

function bodyText(response: S3Response, session: S3Session): string {
  const xml = new TextDecoder('utf-8', { fatal: true }).decode(response.body);
  if (containsCredential(xml, session, true) || /<!DOCTYPE/i.test(xml))
    throw new TypeError('S3 response contains unsupported XML or credentials');
  return xml;
}

function bucketPage(xml: string, maximum: number): models.ListBucketsOutput {
  if (XMLValidator.validate(xml) !== true) throw new TypeError('invalid bucket XML');
  const parsed = xmlParser.parse(xml) as { ListAllMyBucketsResult?: { Buckets?: { Bucket?: unknown }; ContinuationToken?: string } };
  const result = parsed.ListAllMyBucketsResult as typeof parsed.ListAllMyBucketsResult | '';
  if (result === '') return { buckets: [] };
  if (result === undefined || typeof result !== 'object') throw new TypeError('missing ListAllMyBucketsResult');
  const entries = result.Buckets?.Bucket === undefined ? [] :
    Array.isArray(result.Buckets.Bucket) ? result.Buckets.Bucket : [result.Buckets.Bucket];
  const token = result.ContinuationToken ?? '';
  if (entries.length > maximum || typeof token !== 'string' || Buffer.byteLength(token) > 1024)
    throw new TypeError('invalid bucket page');
  const buckets = entries.map((entry: unknown) => {
    if (!entry || typeof entry !== 'object') throw new TypeError('invalid bucket entry');
    const { Name, CreationDate, BucketRegion } = entry as Record<string, unknown>;
    if (typeof Name !== 'string' || typeof CreationDate !== 'string') throw new TypeError('invalid bucket metadata');
    validateBucket(Name);
    if (!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,9})?(?:Z|[+-]\d{2}:\d{2})$/.test(CreationDate) ||
      !parseDate(CreationDate) || CreationDate === '0001-01-01T00:00:00Z') throw new TypeError('invalid bucket creation time');
    if (BucketRegion !== undefined && (typeof BucketRegion !== 'string' || (BucketRegion &&
      !/^[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?$/.test(BucketRegion)))) throw new TypeError('invalid bucket Region');
    const creationDate = CreationDate.replace(/(\.\d*?[1-9])0+(?=Z|[+-])|\.0+(?=Z|[+-])/g, '$1').replace(/\+00:00$/, 'Z');
    return { name: Name, creationDate, ...(BucketRegion ? { region: BucketRegion } : {}) };
  });
  return { buckets, ...(token ? { nextContinuationToken: token } : {}) };
}

function contentLength(value: string): bigint | undefined {
  if (!/^\d{1,19}$/.test(value)) return undefined;
  const size = BigInt(value);
  return size <= (1n << 63n) - 1n ? size : undefined;
}

function exactLength(size: bigint): models.SignedInteger {
  if (size <= BigInt(Number.MAX_SAFE_INTEGER)) return Number(size);
  const nativeJSON = JSON as typeof JSON & { rawJSON(source: string): unknown };
  return decodeSignedInteger(nativeJSON.rawJSON(String(size)));
}

function objectHeaders(response: S3Response, session: S3Session, identity: models.ObjectBytes): models.ObjectBytes {
  const contentType = safeHeader(response, 'content-type', session);
  const eTag = safeHeader(response, 'etag', session);
  const versionId = safeHeader(response, 'x-amz-version-id', session);
  const lastModified = parseDate(header(response, 'last-modified'));
  return { ...identity, ...(contentType ? { contentType } : {}), ...(eTag ? { eTag } : {}),
    ...(versionId ? { versionId } : {}), ...(lastModified ? { lastModified } : {}) };
}

function isSuccess(response: S3Response): boolean { return response.status >= 200 && response.status < 300; }

function inputError(error: unknown): string { return error instanceof Error ? error.message : 'S3 input is invalid'; }

function failure(call: Call, kind: FailureKind, message: string): Failure {
  return { provider: 'amazon-s3', operation: call.operation.operationId, kind, message };
}

function transportFailure(call: Call, subject: string): Failure {
  return failure(call, 'TRANSPORT', `S3 ${subject} request failed`);
}

function defect<T>(call: Call, value: T, message: string): MutationAttempt<T> {
  return newMutationBranch('defect', value, {}, failure(call, 'VALIDATION', message));
}

/** Create a bucket in the configured Region with a bounded send count. */
export class CreateBucketOperation extends S3Mutation<models.CreateBucketInput, models.CreatedBucket> {
  protected readonly contract = definitions.CreateBucketDefinition;
  /** Create the bucket while protecting existing us-east-1 ACLs. */
  async invoke(call: Call, input: models.CreateBucketInput): Promise<MutationAttempt<models.CreatedBucket>> {
    try { validateBucket(input.bucket); }
    catch (error) { return defect(call, { bucket: '', region: '' }, inputError(error)); }
    const region = this.client.region;
    const value = { bucket: input.bucket, region };
    const request: S3Request = { method: 'PUT', bucket: input.bucket };
    if (region !== 'us-east-1' && region !== 'auto') {
      request.headers = { 'content-type': 'application/xml' };
      request.body = Buffer.from('<CreateBucketConfiguration xmlns="http://s3.amazonaws.com/doc/2006-03-01/">' +
        `<LocationConstraint>${region}</LocationConstraint></CreateBucketConfiguration>`);
    }
    const refusesExisting = async () => region === 'us-east-1' && (call.context.attempt ?? 1) === 1 &&
      (await probe(this.client, call, input.bucket))?.response.status === 200;
    return limitedWrite(this.client, call, this.contract, request, 'bucket creation', 'created',
      value, () => value, { refusesExisting });
  }
}

/** Copy an object and check its destination marker before resending. */
export class CopyObjectOperation extends S3Mutation<models.CopyObjectInput, models.CopiedObject> {
  protected readonly contract = definitions.CopyObjectDefinition;
  /** Return the copy acknowledged by S3 or confirmed by its destination marker. */
  async invoke(call: Call, input: models.CopyObjectInput): Promise<MutationAttempt<models.CopiedObject>> {
    const empty = { sourceBucket: '', sourceKey: '', destinationBucket: '', destinationKey: '' };
    const marker = call.idempotencyKey ?? '';
    let sourceBucket: string;
    let destinationBucket: string;
    try {
      sourceBucket = this.client.bucket(input.sourceBucket);
      destinationBucket = this.client.bucket(input.destinationBucket);
      validateKey(input.sourceKey);
      validateKey(input.destinationKey);
      validateCopyHeaders(input, marker);
    } catch (error) { return defect(call, empty, inputError(error)); }
    const value: models.CopiedObject = { sourceBucket, sourceKey: input.sourceKey, destinationBucket,
      destinationKey: input.destinationKey };
    const headers = {
      'content-type': input.contentType,
      'x-amz-copy-source': escapeS3Path(`/${sourceBucket}/${input.sourceKey}`),
      'x-amz-metadata-directive': 'REPLACE',
      'x-amz-meta-dex-idempotency-key': marker,
      ...(input.sourceETag ? { 'x-amz-copy-source-if-match': input.sourceETag } : {}),
      ...Object.fromEntries(Object.entries(input.metadata ?? {}).map(([name, text]) => ['x-amz-meta-' + name, text])),
    };
    const request: S3Request = { method: 'PUT', bucket: destinationBucket, key: input.destinationKey, headers, maxBytes: 65_536 };
    const readBack = async (): Promise<models.CopiedObject | undefined> => {
      const result = await probe(this.client, call, destinationBucket, input.destinationKey);
      if (!result || !isSuccess(result.response)) return undefined;
      const metadata = decodeMetadata(result.response, result.session, destinationBucket, input.destinationKey);
      if (metadata?.metadata?.['dex-idempotency-key'] !== marker) return undefined;
      return { ...value, isFromEarlierAttempt: true, ...(metadata.eTag ? { eTag: metadata.eTag } : {}),
        ...(metadata.versionId ? { versionId: metadata.versionId } : {}) };
    };
    const decode = (response: S3Response, session: S3Session): models.CopiedObject => {
      if (response.isTooLarge || response.body.length > 65_536) throw new TypeError('invalid copy response');
      const xml = bodyText(response, session);
      if (XMLValidator.validate(xml) !== true) throw new TypeError('invalid copy response');
      const parsed = xmlParser.parse(xml) as { CopyObjectResult?: { ETag?: unknown } };
      const eTag = parsed.CopyObjectResult?.ETag;
      if (typeof eTag !== 'string' || !eTag || Buffer.byteLength(eTag) > 128) throw new TypeError('invalid copy ETag');
      const versionId = safeHeader(response, 'x-amz-version-id', session);
      return { ...value, eTag, ...(versionId ? { versionId } : {}) };
    };
    return limitedWrite(this.client, call, this.contract, request, 'object copy', 'copied', value, decode, { readBack });
  }
}

interface LimitedWriteOptions<T> {
  readBack?: () => Promise<T | undefined>;
  refusesExisting?: () => Promise<boolean>;
}

async function limitedWrite<T>(client: S3Client, call: Call, contract: MutationDefinition, request: S3Request,
  subject: string, branch: string, value: T, decode: (response: S3Response, session: S3Session) => T,
  options: LimitedWriteOptions<T>): Promise<MutationAttempt<T>> {
  const maxSends = call.maxSendsOverride ?? definitionMaxSends(contract);
  let fence: ReturnType<typeof newFence>;
  try { fence = newFence(call, contract.stepDefaults.executeMethodTimeoutMs!, { maxSends }); }
  catch { return newMutationBranch('defect', value, {}, failure(call, 'LOCAL_DEFECT', `S3 ${subject} fence could not be initialized`)); }
  const decision = await fence.decide();
  if (decision.kind === 'failClosed') return newMutationRetry(failure(call, 'AVAILABILITY', `S3 ${subject} checkpoint is unavailable`));
  if (options.readBack && (decision.kind === 'readBackRequired' || decision.kind === 'readBackThenResendAllowed')) {
    const confirmed = await options.readBack();
    const emptyResponse = { status: 200, headers: {}, body: new Uint8Array(), isTooLarge: false };
    if (confirmed !== undefined)
      return newMutationBranch(branch, confirmed, client.receipt(call, emptyResponse, request.bucket, request.key));
  }
  if (decision.kind === 'readBackRequired')
    return newMutationUncertain(value, failure(call, 'TRANSPORT', `S3 ${subject} could not be confirmed after the send cap`));
  if (options.refusesExisting && await options.refusesExisting())
    return newMutationBranch('providerRejected', value, {},
      failure(call, 'CONFLICT', 'S3 bucket already exists; recreating it in us-east-1 can reset its ACL'));

  const session = await client.resolveSession(call);
  if (session === null) return newMutationRetry(failure(call, 'AVAILABILITY', transientCredentialMessage));
  const priorSends = decision.priorSendUpperBound ?? 0;
  if (!session) {
    try { await fence.recordNotSent(); }
    catch { return newMutationRetry(failure(call, 'AVAILABILITY', 'S3 unsent checkpoint could not be recorded')); }
    const error = failure(call, 'AUTHENTICATION', credentialMessage);
    return priorSends ? newMutationRetry(error) : newMutationBranch('defect', value, {}, error);
  }
  const unknown = (error: Failure): MutationAttempt<T> =>
    priorSends + 1 >= maxSends ? newMutationUncertain(value, error) : newMutationRetry(error);
  let response: S3Response;
  try { response = await fence.dispatch(signal => client.exchange(call, session, request, signal)); }
  catch (error) {
    if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError)
      return newMutationRetry(failure(call, 'AVAILABILITY', `S3 ${subject} dispatch checkpoint is unavailable`));
    return unknown(transportFailure(call, subject));
  }
  const receipt = client.receipt(call, response, request.bucket, request.key);
  if (isSuccess(response)) {
    try { return newMutationBranch(branch, decode(response, session), receipt); }
    catch { return unknown(failure(call, 'PROTOCOL', `S3 ${subject} response could not be verified`)); }
  }
  const result = classify(call.operation.operationId, subject, response, session, false, client.currentTime());
  const retry = result.retry && (response.status === 429 || response.status === 503);
  const refused = !result.retry && !priorSends && definiteRefusal(response, session);
  if (!retry && !refused) return unknown(result.failure);
  try { await fence.recordCanResend(); }
  catch { return newMutationRetry(failure(call, 'AVAILABILITY', 'S3 resend checkpoint could not be recorded')); }
  return retry ? newMutationRetry(result.failure, result.retryAfterMs) :
    newMutationBranch('providerRejected', value, receipt, result.failure);
}

async function probe(client: S3Client, call: Call, bucket: string, key?: string) {
  const session = await client.resolveSession(call);
  if (!session) return undefined;
  try {
    const response = await client.exchange(call, session, { method: 'HEAD', bucket, ...(key !== undefined ? { key } : {}) });
    return { session, response };
  } catch { return undefined; }
}

function validateCopyHeaders(input: models.CopyObjectInput, marker: string): void {
  if (!input.contentType || Buffer.byteLength(input.contentType) > 256 || !printable(input.contentType))
    throw new TypeError('contentType is invalid');
  new MIMEType(input.contentType);
  const etag = input.sourceETag;
  if (etag && (!printable(etag) || Buffer.byteLength(etag) > 128 || !etag.startsWith('"') || !etag.endsWith('"')))
    throw new TypeError('sourceETag must be a quoted S3 ETag');
  if (!/^[!-~]{1,128}(?![\s\S])/.test(marker)) throw new TypeError('idempotency key is missing or not header-safe');
  let bytes = 'x-amz-meta-dex-idempotency-key'.length + 128;
  for (const [name, value] of Object.entries(input.metadata ?? {})) {
    if (!/^[a-z0-9][a-z0-9._-]{0,127}(?![\s\S])/.test(name) || name === 'dex-idempotency-key' ||
      !value || !printable(value) || value.trim() !== value) throw new TypeError('metadata is invalid');
    bytes += 'x-amz-meta-'.length + name.length + value.length;
  }
  if (bytes > 2048) throw new TypeError('metadata exceeds S3 limit');
}

function printable(value: string): boolean { return /^[ -~]*(?![\s\S])/.test(value); }
