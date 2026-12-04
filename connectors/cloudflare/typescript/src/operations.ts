// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { isIP } from 'node:net';
import { definitionMaxSends, newMutationUncertain, newMutationBranch, newMutationRetry, newQueryBranch, newQueryRetry, type Call, type FailureKind, type Mutation, type MutationAttempt, type Query, type QueryAttempt } from '@superdurable/connectors-sdk';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { isDefiniteRefusal, isRejection, statusRejection, type CloudflareClient, type CloudflareExchange, type CloudflareResponse } from './client.js';
import { ListZonesDefinition, PurgeCacheByURLsDefinition, CreateDNSRecordDefinition, PurgeEntireCacheDefinition, ListDNSRecordsDefinition, GetDNSRecordDefinition, UpdateDNSRecordDefinition, DeleteDNSRecordDefinition } from './generated/definitions.js';
import type { CachePurge, ListZonesInput, PurgeCacheByURLsInput, ZonesPage, CreateDNSRecordInput, DNSRecord, DNSRecordsPage, DeleteDNSRecordInput, DeletedDNSRecord, GetDNSRecordInput, ListDNSRecordsInput, PurgeEntireCacheInput, UpdateDNSRecordInput } from './generated/models.js';

const emptyZonesPage: ZonesPage = { success: false, result: [] };
const emptyCachePurge: CachePurge = { success: false, result: { id: '' } };

/** Read one Cloudflare zone page. */
export class ListZonesOperation implements Query<ListZonesInput, ZonesPage> {
  /** Bind the client. */ constructor(private readonly client: CloudflareClient) {}
  /** Return the generated operation contract. */ definition() { return ListZonesDefinition; }
  /** Send one zone query and classify its outcome. */
  async invoke(call: Call, input: ListZonesInput): Promise<QueryAttempt<ZonesPage>> {
    void input;
    const exchange = await this.client.exchange(call, 'listZones', 'GET', '/zones');
    if (!('response' in exchange)) return queryOutcome(exchange, emptyZonesPage);
    try {
      const value = decodeZonesPage(exchange.response.body);
      return newQueryBranch('listed', value);
    } catch { return newQueryBranch('invalidResponse', emptyZonesPage, {}, failure('listZones', 'PROTOCOL', 'response was malformed')); }
  }
}

/** Purge a set of URLs from one Cloudflare zone. */
export class PurgeCacheByURLsOperation implements Mutation<PurgeCacheByURLsInput, CachePurge> {
  /** Bind the client. */ constructor(private readonly client: CloudflareClient) {}
  /** Return the generated operation contract. */ definition() { return PurgeCacheByURLsDefinition; }
  /** Identify repeat-safe purges by the stable Dex Call ID. */ idempotencyKey(callId: string): string { return callId; }
  /** Validate and send one URL purge. */
  async invoke(call: Call, input: PurgeCacheByURLsInput): Promise<MutationAttempt<CachePurge>> {
    if (!input.zoneId?.trim() || !input.urls || input.urls.length < 1 || input.urls.length > 30) {
      return newMutationBranch('defect', emptyCachePurge, {}, failure('purgeCacheByURLs', 'VALIDATION', 'zoneId and 1 to 30 URLs are required'));
    }
    if (!input.urls.every(isAbsoluteHTTPURL)) {
      return newMutationBranch('defect', emptyCachePurge, {}, failure('purgeCacheByURLs', 'VALIDATION', 'each URL must be an absolute HTTP or HTTPS URL'));
    }
    const path = `/zones/${goPathEscape(input.zoneId)}/purge_cache`;
    const body = Buffer.from(JSON.stringify({ files: input.urls }), 'utf8');
    const exchange = await this.client.exchange(call, 'purgeCacheByURLs', 'POST', path, body, true);
    if (!('response' in exchange)) {
      if (exchange.disposition === 'invalidResponse') return newMutationRetry(exchange.failure);
      return mutationOutcome(exchange, emptyCachePurge);
    }
    try {
      const value = decodeCachePurge(exchange.response.body);
      return newMutationBranch('purged', value);
    } catch { return newMutationRetry(failure('purgeCacheByURLs', 'PROTOCOL', 'response was malformed')); }
  }
}

function queryOutcome(exchange: Exclude<CloudflareExchange, { response: unknown }>, empty: ZonesPage): QueryAttempt<ZonesPage> {
  if (exchange.disposition === 'retry') return newQueryRetry(exchange.failure, exchange.retryAfterMs);
  return newQueryBranch(exchange.disposition === 'notFound' ? 'providerRejected' : exchange.disposition, empty, {}, exchange.failure);
}
function mutationOutcome(exchange: Exclude<CloudflareExchange, { response: unknown }>, empty: CachePurge): MutationAttempt<CachePurge> {
  if (exchange.disposition === 'retry') return newMutationRetry(exchange.failure, exchange.retryAfterMs);
  return newMutationBranch(exchange.disposition, empty, {}, exchange.failure);
}
function failure(operation: string, kind: FailureKind, message: string) {
  return { kind, provider: 'cloudflare', operation, message } as const;
}
function isAbsoluteHTTPURL(rawURL: string): boolean {
  if ([...rawURL].some(character => character.charCodeAt(0) < 32 || character.charCodeAt(0) === 127)) return false;
  if (/%(?![0-9a-fA-F]{2})/.test(rawURL)) return false;
  const authority = /^(https?):\/\/([^/?#]+)/.exec(rawURL);
  const scheme = authority?.[1];
  const host = authority?.[2];
  if (!scheme || !host || host.includes('@')) return false;
  const portStart = host.startsWith('[') ? host.lastIndexOf(']') + 1 : host.indexOf(':');
  if (host.startsWith('[') && portStart === 0) return false;
  const hostname = portStart > 0 ? host.slice(0, portStart) : host;
  const port = portStart > 0 ? host.slice(portStart) : '';
  if (port && !/^:[0-9]*$/.test(port)) return false;
  try {
    const url = new URL(`${scheme}://${hostname}/`);
    return !!url.host;
  } catch { return false; }
}

function goPathEscape(value: string): string {
  let escaped = '';
  for (const byte of Buffer.from(value, 'utf8')) {
    const character = String.fromCharCode(byte);
    escaped += /[A-Za-z0-9._~$&+:=@-]/.test(character) ? character : `%${byte.toString(16).toUpperCase().padStart(2, '0')}`;
  }
  return escaped;
}

function decodeZonesPage(body: Uint8Array): ZonesPage {
  const document = parseObject(body);
  if (document.success !== true || !Array.isArray(document.result)) throw new Error('missing successful zone result');
  return { success: true, result: document.result.map(item => {
    const zone = item === null ? {} : requireObject(item);
    return { id: goString(zone.id), name: goString(zone.name), status: goString(zone.status) };
  }) };
}

function decodeCachePurge(body: Uint8Array): CachePurge {
  const document = parseObject(body);
  if (document.success !== true) throw new Error('purge was not accepted');
  const result = document.result == null ? {} : requireObject(document.result);
  return { success: true, result: { id: goString(result.id) } };
}

function parseObject(body: Uint8Array): Record<string, unknown> {
  return requireObject(JSON.parse(Buffer.from(body).toString('utf8')) as unknown);
}
function requireObject(value: unknown): Record<string, unknown> {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new Error('response is not an object');
  return value as Record<string, unknown>;
}
function goString(value: unknown): string {
  if (value === null || value === undefined) return '';
  if (typeof value !== 'string') throw new Error('response field is not a string');
  return value;
}


/** Create a DNS record in a selected zone. */
export class CreateDNSRecordOperation implements Mutation<CreateDNSRecordInput, DNSRecord> {
  /** Bind the provider client. */ constructor(private readonly client: CloudflareClient) {}
  /** Return the manifest-generated operation contract. */ definition() { return CreateDNSRecordDefinition; }
  /** Correlate retries with the stable Dex call ID. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate the request and classify its outcome. */
  async invoke(call: Call, input: CreateDNSRecordInput): Promise<MutationAttempt<DNSRecord>> {
    const operation = 'createDNSRecord';
    if (!validID(input.zoneId) || !validRecord(input)) return mutationDefect(operation, emptyRecord(), 'zone or DNS record is invalid');
    const body = recordBody(input);
    const definition = this.definition();
    const cap = call.maxSendsOverride ?? definitionMaxSends(definition);
    let fence: Fence;
    try { fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends: cap }); }
    catch { return newMutationBranch('defect', emptyRecord(), {}, failure(operation, 'LOCAL_DEFECT', 'dispatch fence could not be initialized')); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return createRetry('TRANSPORT', 'dispatch checkpoint could not be trusted');
    const prior = decision.priorSendUpperBound ?? 0;
    const token = await this.client.resolveToken(call, operation);
    if (typeof token !== 'string') {
      if (prior) return createRetry('TRANSPORT', 'earlier possible write remains unconfirmed');
      return newMutationBranch('defect', emptyRecord(), {}, failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable'));
    }
    const path = recordsPath(input.zoneId);
    if (decision.marker?.providerId) {
      const recordID = decision.marker.providerId;
      if (!validID(recordID)) return uncertainCreation('PROTOCOL', 'saved provider identity is invalid');
      const readBack = await this.readBack(call, path + '/' + recordID);
      if (readBack) return readBack;
    }
    if (decision.kind === 'readBackRequired') return uncertainCreation('TRANSPORT', 'earlier creation cannot be confirmed');
    const canResend = prior + 1 < cap;
    let response: CloudflareResponse;
    try { response = await fence.dispatch(signal => this.client.request(call, token, 'POST', path, body, signal)); }
    catch (error) {
      if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError ||
        error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError))
        return createRetry('AVAILABILITY', 'creation was not dispatched');
      return unknownCreation('TRANSPORT', 'creation outcome is unknown', canResend);
    }
    return resolveCreation(response, fence, prior, canResend);
  }

  private async readBack(call: Call, path: string): Promise<MutationAttempt<DNSRecord> | undefined> {
    const token = await this.client.resolveToken(call, 'createDNSRecord');
    if (typeof token === 'string') {
      const response = await this.client.request(call, token, 'GET', path);
      if (response.status === 404) return undefined;
      if (response.status === 200 && !response.error) {
        try { return newMutationBranch('created', decodeRecord(response.body)); }
        catch { return createRetry('AVAILABILITY', 'creation read-back unavailable'); }
      }
    }
    return createRetry('AVAILABILITY', 'creation read-back unavailable');
  }
}


/** Purge the entire cache for one explicit zone. */
export class PurgeEntireCacheOperation implements Mutation<PurgeEntireCacheInput, CachePurge> {
  /** Bind the provider client. */ constructor(private readonly client: CloudflareClient) {}
  /** Return the manifest-generated operation contract. */ definition() { return PurgeEntireCacheDefinition; }
  /** Correlate retries with the stable Dex call ID. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate the request and classify its outcome. */
  async invoke(call: Call, input: PurgeEntireCacheInput): Promise<MutationAttempt<CachePurge>> {
    const operation = 'purgeEntireCache';
    if (!validID(input.zoneId)) return mutationDefect(operation, emptyCachePurge, 'zoneId is invalid');
    const result = await this.client.exchange(call, operation, 'POST', '/zones/' + input.zoneId + '/purge_cache',
      Buffer.from('{"purge_everything":true}'), true);
    return decodeMutation(result, operation, emptyCachePurge, 'purged', decodeCachePurge);
  }
}


/** Read a page of DNS records in a selected zone. */
export class ListDNSRecordsOperation implements Query<ListDNSRecordsInput, DNSRecordsPage> {
  /** Bind the provider client. */ constructor(private readonly client: CloudflareClient) {}
  /** Return the manifest-generated operation contract. */ definition() { return ListDNSRecordsDefinition; }

  /** Validate the request and classify its outcome. */
  async invoke(call: Call, input: ListDNSRecordsInput): Promise<QueryAttempt<DNSRecordsPage>> {
    const operation = 'listDNSRecords';
    const empty: DNSRecordsPage = { records: [], page: 0, totalPages: 0 };
    const page = input.page ?? 0;
    const perPage = input.perPage ?? 0;
    if (!validID(input.zoneId) || !Number.isSafeInteger(page) || page < 0 || !Number.isSafeInteger(perPage) || perPage < 0 || perPage > 100)
      return newQueryBranch('defect', empty, {}, failure(operation, 'VALIDATION', 'zoneId or pagination is invalid'));
    const path = recordsPath(input.zoneId) + `?page=${page || 1}&per_page=${perPage || 100}`;
    const result = await this.client.exchange(call, operation, 'GET', path, undefined, true);
    return decodeQuery(result, operation, empty, 'listed', decodePage);
  }
}


/** Read a DNS record by ID. */
export class GetDNSRecordOperation implements Query<GetDNSRecordInput, DNSRecord> {
  /** Bind the provider client. */ constructor(private readonly client: CloudflareClient) {}
  /** Return the manifest-generated operation contract. */ definition() { return GetDNSRecordDefinition; }

  /** Validate the request and classify its outcome. */
  async invoke(call: Call, input: GetDNSRecordInput): Promise<QueryAttempt<DNSRecord>> {
    const operation = 'getDNSRecord';
    const empty = emptyRecord();
    if (!validID(input.zoneId) || !validID(input.recordId))
      return newQueryBranch('defect', empty, {}, failure(operation, 'VALIDATION', 'zoneId or recordId is invalid'));
    const result = await this.client.exchange(call, operation, 'GET', recordsPath(input.zoneId) + '/' + input.recordId, undefined, true);
    return decodeQuery(result, operation, empty, 'found', decodeRecord);
  }
}


/** Replace a DNS record by ID. */
export class UpdateDNSRecordOperation implements Mutation<UpdateDNSRecordInput, DNSRecord> {
  /** Bind the provider client. */ constructor(private readonly client: CloudflareClient) {}
  /** Return the manifest-generated operation contract. */ definition() { return UpdateDNSRecordDefinition; }
  /** Correlate retries with the stable Dex call ID. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate the request and classify its outcome. */
  async invoke(call: Call, input: UpdateDNSRecordInput): Promise<MutationAttempt<DNSRecord>> {
    const operation = 'updateDNSRecord';
    const empty = emptyRecord();
    if (!validID(input.zoneId) || !validID(input.recordId) || !validRecord(input))
      return mutationDefect(operation, empty, 'zone or DNS record is invalid');
    const path = recordsPath(input.zoneId) + '/' + input.recordId;
    const result = await this.client.exchange(call, operation, 'PUT', path, recordBody(input), true);
    return decodeMutation(result, operation, empty, 'updated', decodeRecord);
  }
}


/** Delete a DNS record by ID. */
export class DeleteDNSRecordOperation implements Mutation<DeleteDNSRecordInput, DeletedDNSRecord> {
  /** Bind the provider client. */ constructor(private readonly client: CloudflareClient) {}
  /** Return the manifest-generated operation contract. */ definition() { return DeleteDNSRecordDefinition; }
  /** Correlate retries with the stable Dex call ID. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate the request and classify its outcome. */
  async invoke(call: Call, input: DeleteDNSRecordInput): Promise<MutationAttempt<DeletedDNSRecord>> {
    const operation = 'deleteDNSRecord';
    const empty: DeletedDNSRecord = { id: '' };
    if (!validID(input.zoneId) || !validID(input.recordId))
      return mutationDefect(operation, empty, 'zoneId or recordId is invalid');
    const result = await this.client.exchange(call, operation, 'DELETE', recordsPath(input.zoneId) + '/' + input.recordId, undefined, true);
    return decodeMutation(result, operation, empty, 'deleted', decodeDeletedRecord);
  }
}

const emptyRecord = (): DNSRecord => ({ id: '', type: '', name: '', content: '', ttl: 0, proxied: false });

function recordsPath(zoneId: string): string { return '/zones/' + zoneId + '/dns_records'; }

function validID(value: string): boolean { return /^[A-Za-z0-9_-]{1,32}$/u.exec(value)?.[0] === value; }

function validRecord(input: CreateDNSRecordInput | UpdateDNSRecordInput): boolean {
  if (!validDNSField(input.name, 255) || input.name.trim() !== input.name ||
    !validDNSField(input.content, 2048) || !Number.isInteger(input.ttl) || (input.ttl !== 1 && (input.ttl < 60 || input.ttl > 86400))) return false;
  switch (input.type) {
    case 'A': case 'AAAA': {
      const version = isIP(input.content);
      if (!version || input.content.includes('%')) return false;
      const mapped = version === 6 && new URL('http://[' + input.content + ']/').hostname.startsWith('[::ffff:');
      return (version === 4 || mapped) === (input.type === 'A');
    }
    case 'CNAME': return !/[ /:@]/u.test(input.content);
    default: return input.type === 'TXT' && !input.proxied;
  }
}

function validDNSField(value: string, limit: number): boolean {
  return !!value && Buffer.byteLength(value) <= limit &&
    !/[\p{Cc}\ud800-\udfff]/u.test(value);
}

function recordBody(input: CreateDNSRecordInput | UpdateDNSRecordInput): Uint8Array {
  return Buffer.from(JSON.stringify({ type: input.type, name: input.name, content: input.content,
    ttl: input.ttl, proxied: input.proxied }));
}

function decodeRecord(body: Uint8Array): DNSRecord {
  const document = decodeDNSEnvelope(body);
  return readRecord(requireObject(field(document, 'result')));
}

function decodePage(body: Uint8Array): DNSRecordsPage {
  const document = decodeDNSEnvelope(body);
  const results = field(document, 'result');
  const info = requireObject(field(document, 'result_info'));
  const page = integerField(field(info, 'page'));
  const totalPages = integerField(field(info, 'total_pages'));
  if (!Array.isArray(results) || page < 1 || totalPages < 1) throw new Error('invalid DNS record page');
  return { records: results.map(item => readRecord(requireObject(item))), page, totalPages };
}

function decodeDeletedRecord(body: Uint8Array): DeletedDNSRecord {
  const document = decodeDNSEnvelope(body);
  const id = goString(field(requireObject(field(document, 'result')), 'id'));
  if (!validID(id)) throw new Error('invalid deleted record identity');
  return { id };
}

function decodeDNSEnvelope(body: Uint8Array): Record<string, unknown> {
  const document = requireObject(JSON.parse(Buffer.from(body).toString('utf8'),
    (key: string, value: unknown, context?: { source?: string }) => {
      if (/^(ttl|page|total_pages)$/iu.test(key) && typeof value === 'number' && !/^-?\d+$/u.test(context?.source ?? ''))
        return Number.NaN;
      return value;
    }));
  if (field(document, 'success') !== true) throw new Error('missing successful DNS response');
  return document;
}

function readRecord(record: Record<string, unknown>): DNSRecord {
  const id = goString(field(record, 'id'));
  const type = goString(field(record, 'type'));
  const name = goString(field(record, 'name'));
  const content = goString(field(record, 'content'));
  const ttl = integerField(field(record, 'ttl'));
  const proxied = field(record, 'proxied') ?? false;
  if (!validID(id) || !type || !name || !content || typeof proxied !== 'boolean') throw new Error('incomplete DNS record');
  return { id, type, name, content, ttl, proxied };
}

function field(document: Record<string, unknown>, name: string): unknown {
  return Object.entries(document).reverse().find(([key]) => key.toLowerCase() === name)?.[1];
}

function integerField(value: unknown): number {
  if (value == null) return 0;
  if (typeof value !== 'number' || !Number.isSafeInteger(value)) throw new Error('invalid integer response field');
  return value;
}

function decodeQuery<Output>(
  result: CloudflareExchange, operation: string, empty: Output, branch: string,
  decode: (body: Uint8Array) => Output,
): QueryAttempt<Output> {
  if (!('response' in result)) {
    if (result.disposition === 'retry') return newQueryRetry(result.failure, result.retryAfterMs);
    return newQueryBranch(result.disposition, empty, {}, result.failure);
  }
  try { return newQueryBranch(branch, decode(result.response.body)); }
  catch { return newQueryBranch('invalidResponse', empty, {}, failure(operation, 'PROTOCOL', 'response was malformed')); }
}

function decodeMutation<Output>(
  result: CloudflareExchange, operation: string, empty: Output, branch: string,
  decode: (body: Uint8Array) => Output,
): MutationAttempt<Output> {
  if (!('response' in result)) {
    if (result.disposition === 'retry' || result.disposition === 'invalidResponse')
      return newMutationRetry(result.failure, result.retryAfterMs);
    return newMutationBranch(result.disposition, empty, {}, result.failure);
  }
  try { return newMutationBranch(branch, decode(result.response.body)); }
  catch { return newMutationRetry(failure(operation, 'PROTOCOL', 'response was malformed')); }
}

function mutationDefect<Output>(operation: string, empty: Output, message: string): MutationAttempt<Output> {
  return newMutationBranch('defect', empty, {}, failure(operation, 'VALIDATION', message));
}

async function resolveCreation(
  response: CloudflareResponse, fence: Fence, prior: number, canResend: boolean,
): Promise<MutationAttempt<DNSRecord>> {
  const operation = 'createDNSRecord';
  if (response.error === 'request') return unknownCreation('TRANSPORT', 'creation outcome is unknown', canResend);
  const status = response.status;
  if (status === 429 || status === 503) {
    if (!await recordResend(fence)) return createRetry('AVAILABILITY', 'retry checkpoint unavailable');
    return newMutationRetry(failure(operation, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', `Cloudflare returned HTTP ${status}`), response.retryAfterMs);
  }
  if (status >= 500 || status === 408) return unknownCreation('AVAILABILITY', 'creation outcome is unknown', canResend);
  if (status !== 200) {
    if (prior || !isDefiniteRefusal(response) || !await recordResend(fence))
      return createRetry('TRANSPORT', 'provider write outcome is unknown');
    return newMutationBranch('providerRejected', emptyRecord(), {}, statusRejection(operation, status).failure);
  }
  if (response.error) return unknownCreation('TRANSPORT', 'creation response was incomplete', canResend);
  if (isRejection(response.body)) {
    if (prior || !await recordResend(fence)) return createRetry('TRANSPORT', 'earlier possible write remains unconfirmed');
    return newMutationBranch('providerRejected', emptyRecord(), {}, failure(operation, 'PROVIDER_REJECTION', 'Cloudflare rejected the request'));
  }
  let record: DNSRecord;
  try { record = decodeRecord(response.body); }
  catch { return unknownCreation('PROTOCOL', 'creation response identity is invalid', canResend); }
  try { await fence.recordProviderId(record.id); }
  catch (error) {
    // The response already confirms creation.
    if (!(error instanceof CheckpointError)) throw error;
  }
  return newMutationBranch('created', record);
}

async function recordResend(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); return true; }
  catch (error) {
    if (!(error instanceof CheckpointError)) throw error;
    return false;
  }
}

function createRetry(kind: FailureKind, message: string): MutationAttempt<DNSRecord> {
  return newMutationRetry(failure('createDNSRecord', kind, message));
}

function uncertainCreation(kind: FailureKind, message: string): MutationAttempt<DNSRecord> {
  return newMutationUncertain(emptyRecord(), failure('createDNSRecord', kind, message));
}

function unknownCreation(kind: FailureKind, message: string, canResend: boolean): MutationAttempt<DNSRecord> {
  return canResend ? createRetry(kind, message) : uncertainCreation(kind, message);
}
