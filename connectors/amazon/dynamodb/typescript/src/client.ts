// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash, createHmac } from 'node:crypto';
import { SecretString, newMutationBranch, newMutationRetry, type Mutation, type MutationAttempt, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderStalledError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { DeleteItemDefinition, GetItemDefinition, PutItemDefinition, ScanItemsDefinition, UpdateItemDefinition } from './generated/definitions.js';
import type { Config, Credentials, DeleteItemInput, GetItemInput, ItemPage, ItemResult, ItemWriteResult, PutItemInput, ScanItemsInput, UpdateItemInput } from './generated/models.js';

const emptyItem = (): ItemResult => ({ exists: false, item: {} });
const regionPattern = /^[a-z]{2}(?:-gov)?-[a-z]+-[0-9]+$/;
const tablePattern = /^[A-Za-z0-9_.-]{3,255}$/;
const numberPattern = /^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[Ee][+-]?[0-9]+)?$/;
/** Injectable transport and clock for tests and local applications. */
export interface AmazonDynamoDBClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Signing clock; omitted uses the current time. */ now?: () => Date;
}
interface Exchange { status: number; body: Uint8Array; retryAfterMs: number; error?: 'credential' | 'request' | 'tooLarge' | 'interrupted' }

/** Authenticated DynamoDB client for signed requests. */
export class AmazonDynamoDBClient {
  private readonly endpoint: string;
  private readonly region: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;

  /** Validate the Region, endpoint, and limits without contacting AWS. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: AmazonDynamoDBClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('DynamoDB configuration and credentials are required');
    this.region = config.region || 'us-east-1';
    if (!regionPattern.test(this.region)) throw new TypeError('DynamoDB Region is invalid');
    this.endpoint = validateBaseURL(config.endpoint || `https://dynamodb.${this.region}.amazonaws.com`).replace(/\/+$/, '');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('DynamoDB request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the getItem Query. */ getItem(): GetItemOperation { return new GetItemOperation(this); }

  /** Bind the complete replacement Mutation. */
  putItem(): PutItemOperation { return new PutItemOperation(this); }
  /** Bind the absolute update Mutation. */
  updateItem(): UpdateItemOperation { return new UpdateItemOperation(this); }
  /** Bind the repeat-safe delete Mutation. */
  deleteItem(): DeleteItemOperation { return new DeleteItemOperation(this); }
  /** Bind the bounded scan Query. */
  scanItems(): ScanItemsOperation { return new ScanItemsOperation(this); }

  /** Sign and send one bounded GetItem request. */
  async readItem(call: Call, body: Buffer): Promise<Exchange> {
    return this.sendItemRequest(call, 'GetItem', body);
  }

  /** Sign and send one bounded DynamoDB request using the configured endpoint and Region. */
  async sendItemRequest(call: Call, target: 'GetItem' | 'PutItem' | 'UpdateItem' | 'DeleteItem' | 'Scan', body: Buffer): Promise<Exchange> {
    let accessKey: string; let secretKey: string; let sessionToken: string;
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      accessKey = credentials.accessKeyId instanceof SecretString ? credentials.accessKeyId.reveal() : '';
      secretKey = credentials.secretAccessKey instanceof SecretString ? credentials.secretAccessKey.reveal() : '';
      sessionToken = credentials.sessionToken instanceof SecretString ? credentials.sessionToken.reveal() : '';
    } catch { return emptyExchange('credential'); }
    if (!accessKey || !secretKey || !isHeaderSafeCredential(accessKey) || !isHeaderSafeCredential(secretKey) ||
      (sessionToken && !isHeaderSafeCredential(sessionToken))) return emptyExchange('credential');
    const url = `${this.endpoint}/`;
    const timestamp = this.now().toISOString().replace(/[-:]|\.\d{3}/g, '');
    const day = timestamp.slice(0, 8);
    const headersForSignature: Record<string, string> = {
      'content-length': String(body.length), 'content-type': 'application/x-amz-json-1.0', host: new URL(url).host,
      'x-amz-date': timestamp, 'x-amz-target': `DynamoDB_20120810.${target}`,
    };
    if (sessionToken) headersForSignature['x-amz-security-token'] = sessionToken;
    const signedHeaders = Object.keys(headersForSignature).sort().join(';');
    const canonicalHeaders = Object.entries(headersForSignature).sort(([left], [right]) => left.localeCompare(right)).map(([name, value]) => `${name}:${value.trim()}\n`).join('');
    const payloadHash = createHash('sha256').update(body).digest('hex');
    const canonicalRequest = `POST\n/\n\n${canonicalHeaders}\n${signedHeaders}\n${payloadHash}`;
    const scope = `${day}/${this.region}/dynamodb/aws4_request`;
    const stringToSign = `AWS4-HMAC-SHA256\n${timestamp}\n${scope}\n${createHash('sha256').update(canonicalRequest).digest('hex')}`;
    const hmac = (key: Buffer | string, value: string) => createHmac('sha256', key).update(value).digest();
    const signingKey = hmac(hmac(hmac(hmac(`AWS4${secretKey}`, day), this.region), 'dynamodb'), 'aws4_request');
    const signature = createHmac('sha256', signingKey).update(stringToSign).digest('hex');
    const headers: Record<string, string> = {
      'Content-Type': headersForSignature['content-type']!, 'X-Amz-Date': timestamp,
      'X-Amz-Target': headersForSignature['x-amz-target']!,
      Authorization: `AWS4-HMAC-SHA256 Credential=${accessKey}/${scope}, SignedHeaders=${signedHeaders}, Signature=${signature}`,
    };
    if (sessionToken) headers['X-Amz-Security-Token'] = sessionToken;
    const request: ProviderRequest = { url, method: 'POST', headers, body,
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.endpoint.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal };
    let response: ProviderResponse;
    let isTooLarge = false;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        isTooLarge = true;
      } else if ((error instanceof ProviderTransportError || error instanceof ProviderStalledError) &&
          error.status !== undefined) {
        return { status: error.status, body: new Uint8Array(), retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after')), error: 'interrupted' };
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (isTooLarge || response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    if ([accessKey, secretKey, sessionToken].some(secret => secret && Buffer.from(response.body).includes(secret)))
      return { ...emptyExchange('credential'), status: response.status, retryAfterMs };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Read one item by its complete primary key. */
export class GetItemOperation implements Query<GetItemInput, ItemResult> {
  /** Bind the provider client. */ constructor(private readonly client: AmazonDynamoDBClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetItemDefinition; }
  /** Classify provider outcomes consistently with the Go implementation. */
  async invoke(call: Call, input: GetItemInput): Promise<QueryAttempt<ItemResult>> {
    if (!input || typeof input.tableName !== 'string' || !tablePattern.test(input.tableName) || !validKey(input.key))
      return terminal('defect', 'VALIDATION', 'DynamoDB table or key is invalid');
    const sortedKey = Object.fromEntries(Object.entries(input.key).sort(([left], [right]) => left.localeCompare(right)));
    const body = Buffer.from(JSON.stringify({ TableName: input.tableName, Key: sortedKey, ConsistentRead: input.consistentRead }));
    const exchange = await this.client.readItem(call, body);
    if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'DynamoDB credentials are unavailable or invalid');
    if (exchange.error === 'request') return retry('TRANSPORT', 'DynamoDB request failed');
    if (exchange.status === 429 || (exchange.status !== 200 && isThrottled(exchange.body))) return retry('RATE_LIMIT', 'DynamoDB rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'DynamoDB is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `DynamoDB rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'DynamoDB response exceeded the configured limit');
    if (exchange.error === 'interrupted') return retry('TRANSPORT', 'DynamoDB response was interrupted');
    let document: unknown;
    try { document = JSON.parse(Buffer.from(exchange.body).toString('utf8')) as unknown; }
    catch { return terminal('invalidResponse', 'PROTOCOL', 'DynamoDB returned invalid item JSON'); }
    if (!isObject(document)) return terminal('invalidResponse', 'PROTOCOL', 'DynamoDB returned invalid item JSON');
    const item = document.Item;
    if (item === undefined || item === null || (isObject(item) && Object.keys(item).length === 0)) return newQueryBranch('missing', emptyItem());
    if (!isObject(item) || Object.entries(item).some(([name, value]) => !name || !isObject(value) || Object.keys(value).length !== 1))
      return terminal('invalidResponse', 'PROTOCOL', 'DynamoDB returned invalid item JSON');
    return newQueryBranch('found', { exists: true, item });
  }
}
function validKey(key: unknown): key is Record<string, Record<string, string>> {
  if (!isObject(key) || ![1, 2].includes(Object.keys(key).length)) return false;
  return Object.entries(key).every(([name, attribute]) => {
    if (!name || Buffer.byteLength(name) > 255 || [...name].some(character => character.charCodeAt(0) === 0 || character === '\r' || character === '\n') || !isObject(attribute) || Object.keys(attribute).length !== 1) return false;
    const [kind, value] = Object.entries(attribute)[0]!;
    if (typeof value !== 'string' || !value) return false;
    if (kind === 'S') return true;
    if (kind === 'N') return numberPattern.test(value);
    if (kind === 'B') return /^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(value);
    return false;
  });
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function isThrottled(body: Uint8Array): boolean {
  try { const document = JSON.parse(Buffer.from(body).toString('utf8')) as unknown;
    if (!isObject(document) || typeof document.__type !== 'string') return false;
    return ['ProvisionedThroughputExceededException', 'ThrottlingException', 'RequestLimitExceeded', 'TransactionConflictException'].includes(document.__type.split('#').at(-1) ?? '');
  } catch { return false; }
}
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'amazon-dynamodb', operation: 'getItem', kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<ItemResult> { return newQueryBranch(branch, emptyItem(), {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<ItemResult> { return newQueryRetry(failure(kind, message), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}

/** Replace one complete item including its primary key. */
export class PutItemOperation implements Mutation<PutItemInput, ItemWriteResult> {
  /** Bind the provider client. */
  constructor(private readonly client: AmazonDynamoDBClient) {}
  /** Return the generated replacement contract. */
  definition() { return PutItemDefinition; }
  /** Correlate repeat-safe replacements with the Dex call. */
  idempotencyKey(callId: string): string { return callId; }
  /** Replace the item using the supplied absolute values. */
  async invoke(call: Call, input: PutItemInput): Promise<MutationAttempt<ItemWriteResult>> {
    if (!tablePattern.test(input.tableName) || !validItem(input.item))
      return invalidWrite('putItem', 'DynamoDB table or item is invalid');
    return writeItem(this.client, call, 'putItem', 'PutItem', 'written', {
      TableName: input.tableName, Item: sortedMap(input.item),
    });
  }
}

/** Set absolute non-key attributes using expression aliases. */
export class UpdateItemOperation implements Mutation<UpdateItemInput, ItemWriteResult> {
  /** Bind the provider client. */
  constructor(private readonly client: AmazonDynamoDBClient) {}
  /** Return the generated update contract. */
  definition() { return UpdateItemDefinition; }
  /** Correlate repeat-safe updates with the Dex call. */
  idempotencyKey(callId: string): string { return callId; }
  /** Update the supplied attributes without changing the key. */
  async invoke(call: Call, input: UpdateItemInput): Promise<MutationAttempt<ItemWriteResult>> {
    const { tableName, key, attributes } = input;
    if (!tablePattern.test(tableName) || !validKey(key) || !validItem(attributes))
      return invalidWrite('updateItem', 'DynamoDB table, key, or attributes are invalid');
    const names = Object.keys(attributes).sort(compareUTF8);
    if (names.some(name => Object.hasOwn(key, name)))
      return invalidWrite('updateItem', 'DynamoDB key attributes cannot be updated');
    const aliases: Record<string, string> = {};
    const values: Record<string, unknown> = {};
    const assignments = names.map((name, index) => {
      const nameAlias = '#a' + index;
      const valueAlias = ':v' + index;
      aliases[nameAlias] = name;
      values[valueAlias] = attributes[name];
      return nameAlias + ' = ' + valueAlias;
    });
    return writeItem(this.client, call, 'updateItem', 'UpdateItem', 'updated', {
      TableName: tableName,
      Key: sortedMap(key),
      UpdateExpression: 'SET ' + assignments.join(', '),
      ExpressionAttributeNames: sortedMap(aliases),
      ExpressionAttributeValues: sortedMap(values),
    });
  }
}

/** Delete one item by its complete primary key. */
export class DeleteItemOperation implements Mutation<DeleteItemInput, ItemWriteResult> {
  /** Bind the provider client. */
  constructor(private readonly client: AmazonDynamoDBClient) {}
  /** Return the generated deletion contract. */
  definition() { return DeleteItemDefinition; }
  /** Correlate repeat-safe deletions with the Dex call. */
  idempotencyKey(callId: string): string { return callId; }
  /** Delete the item or retry a temporary response. */
  async invoke(call: Call, input: DeleteItemInput): Promise<MutationAttempt<ItemWriteResult>> {
    if (!tablePattern.test(input.tableName) || !validKey(input.key))
      return invalidWrite('deleteItem', 'DynamoDB table or key is invalid');
    return writeItem(this.client, call, 'deleteItem', 'DeleteItem', 'deleted', {
      TableName: input.tableName, Key: sortedMap(input.key),
    });
  }
}

/** Read one bounded page with its continuation key. */
export class ScanItemsOperation implements Query<ScanItemsInput, ItemPage> {
  /** Bind the provider client. */
  constructor(private readonly client: AmazonDynamoDBClient) {}
  /** Return the generated scan contract. */
  definition() { return ScanItemsDefinition; }
  /** Scan one page using the supplied limit and cursor. */
  async invoke(call: Call, input: ScanItemsInput): Promise<QueryAttempt<ItemPage>> {
    const { tableName, limit = 0, exclusiveStartKey } = input;
    if (!tablePattern.test(tableName) || !Number.isInteger(limit) || limit < 0 || limit > 1000 ||
        (exclusiveStartKey !== undefined && !validKey(exclusiveStartKey)))
      return scanBranch('defect', 'VALIDATION', 'DynamoDB scan input is invalid');
    const exchange = await this.client.sendItemRequest(call, 'Scan', jsonBody({
      TableName: tableName,
      ...(limit ? { Limit: limit } : {}),
      ...(exclusiveStartKey ? { ExclusiveStartKey: sortedMap(exclusiveStartKey) } : {}),
    }));
    if (exchange.error === 'credential')
      return scanBranch('defect', 'AUTHENTICATION', 'DynamoDB credentials are unavailable or invalid');
    const transient = transientFailure(exchange, 'scanItems', 'scan');
    if (transient) return newQueryRetry(transient.failure, transient.delay);
    if (exchange.status !== 200) return scanBranch('providerRejected', 'PROVIDER_REJECTION', `DynamoDB rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return scanBranch('invalidResponse', 'RESPONSE_TOO_LARGE', 'DynamoDB response exceeded the configured limit');
    if (exchange.error) return newQueryRetry(operationFailure('scanItems', 'TRANSPORT', 'DynamoDB response was interrupted'));
    const page = decodePage(exchange.body);
    if (!page) return scanBranch('invalidResponse', 'PROTOCOL', 'DynamoDB returned invalid scan JSON');
    return newQueryBranch('scanned', page);
  }
}

function validItem(value: unknown): value is Record<string, unknown> {
  if (!isObject(value)) return false;
  const entries = Object.entries(value);
  return entries.length >= 1 && entries.length <= 400 && entries.every(([name, attribute]) =>
    name.length > 0 && Buffer.byteLength(name) <= 255 && !name.includes('\x00') &&
    !name.includes('\r') && !name.includes('\n') && isObject(attribute) && Object.keys(attribute).length === 1);
}

function compareUTF8(left: string, right: string): number {
  return Buffer.compare(Buffer.from(left), Buffer.from(right));
}

function sortedMap(values: Record<string, unknown>): Record<string, unknown> {
  return Object.fromEntries(Object.entries(values).sort(([left], [right]) => compareUTF8(left, right)));
}

function jsonBody(fields: Record<string, unknown>): Buffer {
  const encoded = JSON.stringify(fields).replace(/[<>&\u2028\u2029]/g, character =>
    '\\u' + character.charCodeAt(0).toString(16).padStart(4, '0'));
  return Buffer.from(encoded);
}

function decodeObject(body: Uint8Array): Record<string, unknown> | undefined {
  try {
    const value: unknown = JSON.parse(Buffer.from(body).toString('utf8'));
    return isObject(value) ? value : undefined;
  } catch { return undefined; }
}

function decodePage(body: Uint8Array): ItemPage | undefined {
  const document = decodeObject(body);
  if (!document) return undefined;
  const { Items: items, Count: count = 0, LastEvaluatedKey: lastEvaluatedKey = null } = document;
  const itemCount = count ?? 0;
  if (!Array.isArray(items) || itemCount !== items.length || !items.every(validItem) ||
      (lastEvaluatedKey !== null && !validKey(lastEvaluatedKey))) return undefined;
  return { items, count: itemCount, lastEvaluatedKey: lastEvaluatedKey ?? {} };
}

async function writeItem(
  client: AmazonDynamoDBClient, call: Call, operation: string, target: 'PutItem' | 'UpdateItem' | 'DeleteItem',
  branch: string, fields: Record<string, unknown>,
): Promise<MutationAttempt<ItemWriteResult>> {
  let body: Buffer;
  try { body = jsonBody(fields); }
  catch { return invalidWrite(operation, 'DynamoDB write input could not be encoded'); }
  const exchange = await client.sendItemRequest(call, target, body);
  const attempt = call.context.attempt;
  if (exchange.error === 'credential') {
    const failure = operationFailure(operation, 'AUTHENTICATION', 'DynamoDB credentials are unavailable or invalid');
    return attempt > 1 ? newMutationRetry(failure) : newMutationBranch('defect', { applied: false }, {}, failure);
  }
  const transient = transientFailure(exchange, operation, 'write');
  if (transient) return newMutationRetry(transient.failure, transient.delay);
  if (exchange.status !== 200) {
    if (attempt <= 1 && isDefiniteRefusal(exchange)) {
      const failure = operationFailure(operation, 'PROVIDER_REJECTION', `DynamoDB rejected HTTP ${exchange.status}`);
      return newMutationBranch('providerRejected', { applied: false }, {}, failure);
    }
    return newMutationRetry(operationFailure(operation, 'TRANSPORT', 'DynamoDB write outcome is unknown'));
  }
  if (exchange.error === 'tooLarge') return newMutationRetry(operationFailure(operation, 'RESPONSE_TOO_LARGE', 'DynamoDB response exceeded the configured limit'));
  if (exchange.error) return newMutationRetry(operationFailure(operation, 'TRANSPORT', 'DynamoDB response was interrupted'));
  if (!decodeObject(exchange.body)) return newMutationRetry(operationFailure(operation, 'PROTOCOL', 'DynamoDB returned invalid write JSON'));
  return newMutationBranch(branch, { applied: true });
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

function isDefiniteRefusal(exchange: Exchange): boolean {
  if (!refusalStatuses.has(exchange.status)) return false;
  const document = decodeObject(exchange.body);
  if (!document || Object.hasOwn(document, 'Attributes')) return false;
  const { __type, code } = document;
  return (__type == null || typeof __type === 'string') && (code == null || typeof code === 'string') && Boolean(__type || code);
}

function transientFailure(exchange: Exchange, operation: string, request: string): { failure: Failure; delay: number } | undefined {
  if (exchange.error === 'request')
    return { failure: operationFailure(operation, 'TRANSPORT', 'DynamoDB request failed'), delay: 0 };
  if (exchange.status === 429 || (exchange.status !== 200 && isThrottled(exchange.body)))
    return { failure: operationFailure(operation, 'RATE_LIMIT', `DynamoDB rate limited the ${request}`), delay: exchange.retryAfterMs };
  if (exchange.status === 408 || exchange.status >= 500)
    return { failure: operationFailure(operation, 'AVAILABILITY', 'DynamoDB is temporarily unavailable'), delay: exchange.retryAfterMs };
  return undefined;
}

function operationFailure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { provider: 'amazon-dynamodb', operation, kind, message };
}

function invalidWrite(operation: string, message: string): MutationAttempt<ItemWriteResult> {
  return newMutationBranch('defect', { applied: false }, {}, operationFailure(operation, 'VALIDATION', message));
}

function scanBranch(branch: string, kind: Failure['kind'], message: string): QueryAttempt<ItemPage> {
  return newQueryBranch(branch, { items: [], count: 0, lastEvaluatedKey: {} }, {}, operationFailure('scanItems', kind, message));
}
