// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { EJSON, BSONError } from 'bson';
import {
  MongoAPIError, MongoClient, MongoNetworkError, MongoOperationTimeoutError, MongoParseError, MongoServerError,
  MongoServerSelectionError,
} from 'mongodb';
import { newQueryBranch, newQueryRetry, type Call, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { AggregateDocumentsDefinition, FindDocumentsDefinition } from './generated/definitions.js';
import type { AggregateDocumentsInput, DocumentSet, FindDocumentsInput } from './generated/models.js';
import type { MongoDBClient } from './client.js';

const emptyDocuments = (): DocumentSet => ({ documents: [] });
const collectionPattern = /^[A-Za-z_][A-Za-z0-9_.-]*$/u;
const javascriptOperators = new Set(['$where', '$function', '$accumulator']);

const readStages = new Set([
  '$match', '$project', '$group', '$sort', '$limit', '$skip', '$unwind', '$addFields',
  '$count', '$lookup', '$facet', '$replaceRoot', '$replaceWith',
]);
const forbiddenPipelineKeys = new Set([...javascriptOperators, '$out', '$merge']);

/** Read bounded canonical Extended JSON documents with MongoDB's native driver. */
export class FindDocumentsOperation implements Query<FindDocumentsInput, DocumentSet> {
  /** Bind one validated client. */ constructor(private readonly client: MongoDBClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return FindDocumentsDefinition; }

  /** Resolve credentials and classify one native find attempt. */
  async invoke(call: Call, input: FindDocumentsInput): Promise<QueryAttempt<DocumentSet>> {
    if (!input || typeof input.collection !== 'string' || !collectionPattern.test(input.collection) ||
        (input.filter !== null && !isObject(input.filter)) || hasForbiddenOperator(input.filter, javascriptOperators))
      return invalidInput('findDocuments', 'MongoDB collection or filter is invalid');
    let filter: Record<string, unknown>;
    try {
      const filterJSON = JSON.stringify(input.filter ?? {});
      if (!filterJSON || Buffer.byteLength(filterJSON, 'utf8') > 64 * 1024) throw new TypeError('filter too large');
      const decoded: unknown = EJSON.parse(filterJSON, { relaxed: false });
      if (!isObject(decoded)) throw new TypeError('filter must be an object');
      filter = decoded;
    } catch { return invalidInput('findDocuments', 'MongoDB filter Extended JSON is invalid'); }

    return readDocuments(this.client, call, input.collection, filter);
  }
}

/** Run a bounded, read-only aggregation through the native MongoDB driver. */
export class AggregateDocumentsOperation implements Query<AggregateDocumentsInput, DocumentSet> {
  /** Bind the model-independent read bounds and per-attempt credential source. */
  constructor(private readonly client: MongoDBClient) {}

  /** Return the manifest aggregation Query contract. */
  definition(): QueryDefinition { return AggregateDocumentsDefinition; }

  /** Validate every stage before resolving credentials or sending the command. */
  async invoke(call: Call, input: AggregateDocumentsInput): Promise<QueryAttempt<DocumentSet>> {
    if (!input || typeof input.collection !== 'string' || !collectionPattern.test(input.collection) ||
        !Array.isArray(input.pipeline) || input.pipeline.length < 1 || input.pipeline.length > 20)
      return invalidInput('aggregateDocuments', 'MongoDB collection or pipeline is invalid');
    const pipeline: Record<string, unknown>[] = [];
    try {
      for (const stage of input.pipeline) {
        if (!isObject(stage)) throw new TypeError('invalid stage');
        const keys = Object.keys(stage);
        if (keys.length !== 1 || !readStages.has(keys[0]!) || hasForbiddenOperator(stage, forbiddenPipelineKeys))
          throw new TypeError('unsupported stage');
        const encoded = JSON.stringify(stage);
        if (stageSize(encoded) > 64 * 1024) throw new TypeError('stage too large');
        const decoded: unknown = EJSON.parse(encoded, { relaxed: false });
        if (!isObject(decoded)) throw new TypeError('invalid Extended JSON');
        pipeline.push(orderedDocument(decoded));
      }
    } catch { return invalidInput('aggregateDocuments', 'MongoDB aggregation stage is invalid'); }
    pipeline.push({ $limit: this.client.configuration.maxDocuments + 1 });
    return readDocuments(this.client, call, input.collection, pipeline);
  }
}

async function readDocuments(
  client: MongoDBClient, call: Call, collectionName: string,
  command: Record<string, unknown> | Record<string, unknown>[],
): Promise<QueryAttempt<DocumentSet>> {
  const isAggregation = Array.isArray(command);
  const operation = isAggregation ? 'aggregateDocuments' : 'findDocuments';
  function branch(branchId: string, kind: Failure['kind'], message: string, output: DocumentSet = emptyDocuments()) {
    return newQueryBranch(branchId, output, {}, { kind, provider: 'mongodb', operation, message });
  }
  function retry(kind: Failure['kind'], message: string): QueryAttempt<DocumentSet> {
    return newQueryRetry({ kind, provider: 'mongodb', operation, message });
  }
  let uri: string;
  try { uri = (await client.credentials.resolve(call, call.context.cancellationSignal)).connectionUri.reveal(); }
  catch { return retry('TRANSPORT', 'MongoDB credentials are unavailable'); }
  if (!validConnectionURI(uri)) return branch('defect', 'AUTHENTICATION', 'MongoDB connection URI is invalid');

  const settings = client.configuration;
  const startedAt = Date.now();
  let driver: MongoClient;
  try {
    driver = client.createDriver(uri, {
      serverSelectionTimeoutMS: settings.timeoutMs, connectTimeoutMS: settings.timeoutMs,
    });
  } catch {
    // The constructor only parses the URI and options, so failures are deterministic; SRV DNS waits for connect().
    return branch('defect', 'VALIDATION', 'MongoDB connection URI was rejected');
  }
  try {
    try { await driver.connect(); } catch (error) {
      if (isDNSLookupError(error)) return retry('TRANSPORT', 'MongoDB DNS lookup failed');
      // TXT record contents, SRV host verification, and missing driver options are configuration defects.
      if (error instanceof MongoParseError || error instanceof MongoAPIError) return branch('defect', 'VALIDATION', 'MongoDB connection URI was rejected');
      throw error;
    }
    const remainingMs = settings.timeoutMs - (Date.now() - startedAt);
    if (remainingMs <= 0) return retry('TRANSPORT', 'MongoDB read was interrupted');
    const deadline = AbortSignal.timeout(remainingMs);
    const signal = call.context.cancellationSignal
      ? AbortSignal.any([deadline, call.context.cancellationSignal]) : deadline;
    const collection = driver.db(settings.database).collection(collectionName);
    const options = { signal, promoteValues: false };
    const cursor = isAggregation
      ? collection.aggregate(command, options)
      : collection.find(command, options).limit(settings.maxDocuments + 1);
    const output: Array<Record<string, unknown>> = [];
    let encodedBytes = 0;
    try {
      for await (const document of cursor) {
        if (output.length >= settings.maxDocuments)
          return branch('truncated', 'RESPONSE_TOO_LARGE', 'MongoDB document count limit was reached', { documents: output });
        let encoded: string;
        let decoded: unknown;
        try {
          encoded = EJSON.stringify(document, { relaxed: false });
          decoded = JSON.parse(encoded) as unknown;
        } catch { return branch('invalidResponse', 'PROTOCOL', 'MongoDB document encoding failed'); }
        if (encoded.includes(uri)) return branch('defect', 'AUTHENTICATION', 'MongoDB response contained a credential');
        if (!isObject(decoded)) return branch('invalidResponse', 'PROTOCOL', 'MongoDB document JSON was invalid');
        encodedBytes += Buffer.byteLength(encoded, 'utf8');
        if (encodedBytes > settings.maxResponseBytes)
          return branch('truncated', 'RESPONSE_TOO_LARGE', 'MongoDB response byte limit was reached', { documents: output });
        output.push(decoded);
      }
    } finally {
      try { await cursor.close(); }
      catch { /* The read decision is fixed; cursor cleanup is best effort. */ }
    }
    return newQueryBranch(isAggregation ? 'aggregated' : 'found', { documents: output });
  } catch (error) {
    if (error instanceof BSONError) return branch('invalidResponse', 'PROTOCOL', 'MongoDB document encoding failed');
    if (error instanceof MongoNetworkError || error instanceof MongoServerSelectionError || error instanceof MongoOperationTimeoutError ||
        (error instanceof Error && error.name === 'AbortError'))
      return retry('TRANSPORT', 'MongoDB read was interrupted');
    if (error instanceof MongoServerError) {
      if (error.code === 50 || error.codeName === 'MaxTimeMSExpired' ||
          ['NetworkError', 'NetworkTimeoutError', 'ExceededTimeLimitError'].some(label => error.hasErrorLabel(label)))
        return retry('TRANSPORT', 'MongoDB read was interrupted');
      if (error.hasErrorLabel('RetryableReadError'))
        return retry('AVAILABILITY', 'MongoDB read is temporarily unavailable');
      return branch('providerRejected', 'PROVIDER_REJECTION', `MongoDB rejected the ${isAggregation ? 'aggregate' : 'find'} command`);
    }
    return retry('TRANSPORT', 'MongoDB read failed');
  } finally {
    try { await driver.close(); }
    catch { /* A read outcome is already fixed; closing is best effort. */ }
  }
}

/** Node reports SRV and TXT resolver failures as plain errors identified only by `syscall` and `code`. */
function isDNSLookupError(error: unknown): boolean {
  if (!(error instanceof Error)) return false;
  const { syscall, code } = error as Error & { syscall?: unknown; code?: unknown };
  return (syscall === 'querySrv' || syscall === 'queryTxt') && typeof code === 'string';
}
function validConnectionURI(uri: string): boolean {
  return uri.length <= 4096 && !uri.includes('\0') && !uri.includes('\r') && !uri.includes('\n') &&
    (uri.startsWith('mongodb://') || uri.startsWith('mongodb+srv://'));
}
function isObject(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}
/** Go marshals map keys in UTF-8 order, which determines compound sort precedence. */
function orderedDocument(document: Record<string, unknown>): Record<string, unknown> {
  function orderedValue(value: unknown): unknown {
    if (Array.isArray(value)) return value.map(orderedValue);
    if (!isObject(value) || Object.getPrototypeOf(value) !== Object.prototype) return value;
    const entries = orderedEntries(value);
    const object = Object.fromEntries(entries);
    // JavaScript objects enumerate integer keys numerically. BSON maps preserve the Go field order.
    return Object.keys(object).some((key, index) => key !== entries[index]![0]) ? new Map(entries) : object;
  }
  function orderedEntries(value: Record<string, unknown>): [string, unknown][] {
    return Object.keys(value)
      .sort((left, right) => Buffer.compare(Buffer.from(left), Buffer.from(right)))
      .map(key => [key, orderedValue(value[key])]);
  }
  return Object.fromEntries(orderedEntries(document));
}
function stageSize(encoded: string): number {
  // Go's encoding/json escapes HTML characters and both Unicode line separators in marshaled stages.
  const htmlCharacters = encoded.match(/[<>&]/gu)?.length ?? 0;
  const separators = encoded.match(/[\u2028\u2029]/gu)?.length ?? 0;
  return Buffer.byteLength(encoded) + 5 * htmlCharacters + 3 * separators;
}
function hasForbiddenOperator(value: unknown, forbidden: ReadonlySet<string>): boolean {
  if (Array.isArray(value)) return value.some(child => hasForbiddenOperator(child, forbidden));
  return isObject(value) && Object.entries(value).some(([key, child]) =>
    forbidden.has(key) || hasForbiddenOperator(child, forbidden));
}
function invalidInput(operation: string, message: string): QueryAttempt<DocumentSet> {
  return newQueryBranch('defect', emptyDocuments(), {}, { kind: 'VALIDATION', provider: 'mongodb', operation, message });
}
