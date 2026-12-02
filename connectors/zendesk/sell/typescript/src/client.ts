// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry, type Call, type CallID, type IdempotencyKey, type Mutation, type MutationAttempt, type MutationDefinition, type ReceiptDraft, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { CreateLeadDefinition, CreateRecordDefinition, DeleteLeadDefinition, DeleteRecordDefinition, GetLeadDefinition, GetRecordDefinition, ListLeadsDefinition, ListRecordsDefinition, UpdateLeadDefinition, UpdateRecordDefinition } from './generated/definitions.js';
import type { Config, CreateLeadInput, CreateRecordInput, Credentials, DeleteLeadInput, DeleteLeadOutput, DeleteRecordInput, DeleteRecordOutput, GetLeadInput, GetRecordInput, LeadMetadata, LeadsPage, ListLeadsInput, ListRecordsInput, RecordsPage, SellRecord, UpdateLeadInput, UpdateRecordInput } from './generated/models.js';

const emptyPage = (): LeadsPage => ({ leads: [], page: 0, perPage: 0 });
const emptyLead = (): LeadMetadata => ({ id: 0, firstName: '', lastName: '', emailAddress: '', organizationName: '' });
const userAgent = 'Dex Connector (https://superdurable.io)';

/** Optional transport dependency for provider tests and local Dex examples. */
export interface ZendeskSellClientOptions {
  /** One bounded provider request sender. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

const requestProvider = Symbol("requestProvider");

interface ProviderOutcome {
  body?: Uint8Array;
  branch?: string;
  failure?: Failure;
  retry?: boolean;
  retryAfterMs?: number;
}

/** Authenticated Zendesk Sell CRM API v2 client with call-time credential resolution. */
export class ZendeskSellClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate connection configuration without contacting Zendesk Sell. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: ZendeskSellClientOptions = {}) {
    if (!credentials) throw new TypeError('Zendesk Sell credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl || 'https://api.getbase.com/v2');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('Zendesk Sell timeout is invalid');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Zendesk Sell response limit is invalid');
    this.sendRequest = options.send ?? sendProviderRequest;
  }

  /** Bind the lead page Query. */ listLeads(): ListLeadsOperation { return new ListLeadsOperation(this); }
  /** Bind the lead metadata Query. */ getLead(): GetLeadOperation { return new GetLeadOperation(this); }

  /** Bind the ListRecords Query. */ listRecords(): ListRecordsOperation { return new ListRecordsOperation(this); }
  /** Bind the GetRecord Query. */ getRecord(): GetRecordOperation { return new GetRecordOperation(this); }
  /** Bind the CreateRecord Mutation. */ createRecord(): CreateRecordOperation { return new CreateRecordOperation(this); }
  /** Bind the UpdateRecord Mutation. */ updateRecord(): UpdateRecordOperation { return new UpdateRecordOperation(this); }
  /** Bind the DeleteRecord Mutation. */ deleteRecord(): DeleteRecordOperation { return new DeleteRecordOperation(this); }
  /** Bind the CreateLead Mutation. */ createLead(): CreateLeadOperation { return new CreateLeadOperation(this); }
  /** Bind the UpdateLead Mutation. */ updateLead(): UpdateLeadOperation { return new UpdateLeadOperation(this); }
  /** Bind the DeleteLead Mutation. */ deleteLead(): DeleteLeadOperation { return new DeleteLeadOperation(this); }

  /** Send one read and classify transport, HTTP, and response-size outcomes. */
  async exchange(call: Call, operation: string, path: string, hasNotFound: boolean): Promise<ProviderOutcome> {
    const response = await this[requestProvider](call, 'GET', path);
    const status = response.status;
    if (response.error === 'credential') return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', credentialMessage) };
    if (!status) return { retry: true, failure: failure(operation, 'TRANSPORT', 'Zendesk Sell request failed') };
    if (status === 429) return { retry: true, retryAfterMs: response.retryAfterMs, failure: failure(operation, 'RATE_LIMIT', 'Zendesk Sell rate limited the request') };
    if (status === 408 || status >= 500) return { retry: true, retryAfterMs: response.retryAfterMs, failure: failure(operation, 'AVAILABILITY', 'Zendesk Sell is temporarily unavailable') };
    if (status === 404 && hasNotFound) return { branch: 'notFound', failure: failure(operation, 'NOT_FOUND', 'Zendesk Sell did not find the resource') };
    if (status !== 200) return { branch: 'providerRejected', failure: failure(operation, 'PROVIDER_REJECTION', `Zendesk Sell rejected HTTP ${status}`) };
    if (response.error === 'size') return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'Zendesk Sell response exceeded the configured limit') };
    if (response.error) return { retry: true, failure: failure(operation, 'TRANSPORT', 'Zendesk Sell response was interrupted') };
    return { body: response.body };
  }

  async [requestProvider](
    call: Call, method: 'GET' | 'POST' | 'PUT' | 'DELETE', path: string,
    payload?: Uint8Array, signal = call.context.cancellationSignal,
  ): Promise<Exchange> {
    let accessToken: string;
    try {
      const resolved = await this.credentials.resolve(call, signal);
      accessToken = resolved.accessToken instanceof SecretString ? resolved.accessToken.reveal() : '';
    } catch { return { status: 0, error: 'credential' }; }
    if (!isHeaderSafeCredential(accessToken)) return { status: 0, error: 'credential' };
    const headers: Record<string, string> = { Accept: 'application/json', Authorization: `Bearer ${accessToken}`, 'User-Agent': userAgent };
    if (payload !== undefined) headers['Content-Type'] = 'application/json';
    const request: ProviderRequest = {
      url: `${this.baseUrl}${path}`, method, headers, ...(payload === undefined ? {} : { body: payload }),
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseUrl.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal,
    };
    try {
      const response = await this.sendRequest(request);
      const retryAfterMs = parseRetryAfter(headerValue(response.headers['retry-after']));
      if (response.body.length > this.maxResponseBytes) return { status: response.status, retryAfterMs, error: 'size' };
      return { status: response.status, retryAfterMs, body: response.body };
    } catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        return { status: error.status, retryAfterMs: parseRetryAfter(headerValue(error.headers?.['retry-after'])), error: 'size' };
      }
      return { status: 0, error: 'transport' };
    }
  }
}

/** Read one bounded page of Zendesk Sell lead identities. */
export class ListLeadsOperation implements Query<ListLeadsInput, LeadsPage> {
  /** Bind the provider client. */ constructor(private readonly client: ZendeskSellClient) {}
  /** Return the manifest-generated operation definition. */ definition(): QueryDefinition { return ListLeadsDefinition; }
  /** Read one lead page. */
  async invoke(call: Call, input: ListLeadsInput): Promise<QueryAttempt<LeadsPage>> {
    if (!input || !Number.isSafeInteger(input.page) || input.page < 1 || !Number.isSafeInteger(input.perPage) || input.perPage < 1 || input.perPage > 100) return terminal('listLeads', 'defect', 'VALIDATION', 'lead page number or size is invalid', emptyPage());
    const result = await this.client.exchange(call, 'listLeads', `/leads?page=${input.page}&per_page=${input.perPage}`, false);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyPage(), {}, result.failure);
    const document = parseJSON(result.body!);
    if (!isObject(document) || !Array.isArray(document.items)) return invalid('listLeads', emptyPage());
    const leads: LeadMetadata[] = [];
    for (const item of document.items) {
      const lead = decodeLead(isObject(item) ? item.data : undefined);
      if (!lead) return invalid('listLeads', emptyPage());
      leads.push(lead);
    }
    return newQueryBranch('listed', { leads, page: input.page, perPage: input.perPage });
  }
}

/** Read one Zendesk Sell lead's identity without custom fields. */
export class GetLeadOperation implements Query<GetLeadInput, LeadMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: ZendeskSellClient) {}
  /** Return the manifest-generated operation definition. */ definition(): QueryDefinition { return GetLeadDefinition; }
  /** Validate the lead ID and read its metadata. */
  async invoke(call: Call, input: GetLeadInput): Promise<QueryAttempt<LeadMetadata>> {
    if (!isValidLeadID(input)) return terminal('getLead', 'defect', 'VALIDATION', 'lead ID must be a positive decimal identifier', emptyLead());
    const result = await this.client.exchange(call, 'getLead', `/leads/${input.leadId}`, true);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyLead(), {}, result.failure);
    const document = parseJSON(result.body!);
    const lead = decodeLead(isObject(document) ? document.data : undefined);
    if (!lead) return invalid('getLead', emptyLead());
    return newQueryBranch('found', lead);
  }
}

function isValidLeadID(input: GetLeadInput): boolean {
  return isPositiveID(input?.leadId);
}
function isPositiveID(identifier: unknown): identifier is string {
  if (typeof identifier !== 'string' || !/^[0-9]+$/.test(identifier)) return false;
  const significantDigits = identifier.replace(/^0+/, '');
  return significantDigits.length > 0 && significantDigits.length <= 19 && BigInt(significantDigits) <= 9223372036854775807n;
}
function decodeLead(value: unknown): LeadMetadata | undefined {
  if (!isObject(value) || !isPositiveSafeInteger(value.id)) return undefined;
  const firstName = optionalString(value.first_name);
  const lastName = optionalString(value.last_name);
  const emailAddress = optionalString(value.email);
  const organizationName = optionalString(value.organization_name);
  if (firstName === undefined || lastName === undefined || emailAddress === undefined || organizationName === undefined) return undefined;
  return { id: value.id, firstName, lastName, emailAddress, organizationName };
}
function optionalString(value: unknown): string | undefined { return value === undefined || value === null ? '' : typeof value === 'string' ? value : undefined; }
function isPositiveSafeInteger(value: unknown): value is number { return typeof value === 'number' && Number.isSafeInteger(value) && value > 0; }
function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { provider: 'zendesk-sell', operation, kind, message }; }
function terminal<Output>(operation: string, branch: string, kind: Failure['kind'], message: string, empty: Output): QueryAttempt<Output> { return newQueryBranch(branch, empty, {}, failure(operation, kind, message)); }
function invalid<Output>(operation: string, empty: Output): QueryAttempt<Output> { return terminal(operation, 'invalidResponse', 'PROTOCOL', 'Zendesk Sell returned invalid JSON', empty); }
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function parseJSON(body: Uint8Array): unknown { try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; } }
function headerValue(value: string | string[] | undefined): string { return Array.isArray(value) ? value[0] ?? '' : value ?? ''; }

interface Exchange {
  status: number;
  retryAfterMs?: number;
  body?: Uint8Array;
  error?: 'credential' | 'transport' | 'size';
}

const credentialMessage = 'connection credentials are unavailable or invalid';
const emptyRecord: SellRecord = { id: 0, resource: '' };
const emptyRecordsPage: RecordsPage = { resource: '', records: [], page: 0, perPage: 0 };
const recordFields: ReadonlyMap<string, ReadonlySet<string>> = new Map([
  ['contacts', new Set('name first_name last_name is_organization contact_id parent_organization_id owner_id customer_status prospect_status title description industry website email phone mobile tags custom_fields'.split(' '))],
  ['deals', new Set('name value currency hot stage_id source_id loss_reason_id unqualified_reason_id contact_id owner_id estimated_close_date customized_win_likelihood tags custom_fields'.split(' '))],
  ['tasks', new Set('content due_date owner_id resource_type resource_id completed remind_at'.split(' '))],
  ['notes', new Set('resource_type resource_id content is_important tags type'.split(' '))],
]);

async function listRecords(client: ZendeskSellClient, call: Call, input: ListRecordsInput): Promise<QueryAttempt<RecordsPage>> {
  const operation = 'listRecords';
  if (!input || !recordFields.has(input.resource) || !Number.isSafeInteger(input.page) || input.page < 1 || !Number.isSafeInteger(input.perPage) || input.perPage < 1 || input.perPage > 100) {
    return terminal(operation, 'defect', 'VALIDATION', 'resource, page, or page size is invalid', emptyRecordsPage);
  }
  const result = await client.exchange(call, operation, `/${input.resource}?page=${input.page}&per_page=${input.perPage}`, false);
  if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
  if (result.failure) return newQueryBranch(result.branch!, emptyRecordsPage, {}, result.failure);
  const document = parseJSON(result.body!);
  if (!isObject(document) || !Array.isArray(document.items)) return invalid(operation, emptyRecordsPage);
  const records: SellRecord[] = [];
  for (const item of document.items) {
    const record = decodeRecord(item, input.resource);
    if (!record) return invalid(operation, emptyRecordsPage);
    records.push(record);
  }
  return newQueryBranch('listed', { resource: input.resource, records, page: input.page, perPage: input.perPage });
}

async function getRecord(client: ZendeskSellClient, call: Call, input: GetRecordInput): Promise<QueryAttempt<SellRecord>> {
  const operation = 'getRecord';
  if (!input || !recordFields.has(input.resource) || !isPositiveID(input.recordId)) {
    return terminal(operation, 'defect', 'VALIDATION', 'resource or record ID is invalid', emptyRecord);
  }
  const result = await client.exchange(call, operation, `/${input.resource}/${input.recordId}`, true);
  if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
  if (result.failure) return newQueryBranch(result.branch!, emptyRecord, {}, result.failure);
  const record = decodeRecord(parseJSON(result.body!), input.resource);
  return record ? newQueryBranch('found', record) : invalid(operation, emptyRecord);
}

async function createRecord(client: ZendeskSellClient, call: Call, input: CreateRecordInput): Promise<MutationAttempt<SellRecord>> {
  const operation = 'createRecord';
  const payload = input && recordPayload(input.resource, input.fields, true);
  if (!payload) return writeDefect(call, operation, emptyRecord, 'record fields or resource are invalid');
  return limitedCreate(client, call, operation, `/${input.resource}`, payload, emptyRecord,
    document => decodeRecord(document, input.resource), CreateRecordDefinition);
}

async function updateRecord(client: ZendeskSellClient, call: Call, input: UpdateRecordInput): Promise<MutationAttempt<SellRecord>> {
  const operation = 'updateRecord';
  const payload = input && recordPayload(input.resource, input.fields, false);
  if (!payload || !isPositiveID(input.recordId)) return writeDefect(call, operation, emptyRecord, 'record ID, fields, or resource are invalid');
  return safeWrite(client, call, operation, 'PUT', `/${input.resource}/${input.recordId}`, input.recordId, emptyRecord,
    document => decodeRecord(document, input.resource), payload);
}

async function deleteRecord(client: ZendeskSellClient, call: Call, input: DeleteRecordInput): Promise<MutationAttempt<DeleteRecordOutput>> {
  const operation = 'deleteRecord';
  const empty = { resource: '', recordId: '' };
  if (!input || !recordFields.has(input.resource) || !isPositiveID(input.recordId)) {
    return writeDefect(call, operation, empty, 'resource or record ID is invalid');
  }
  return safeWrite(client, call, operation, 'DELETE', `/${input.resource}/${input.recordId}`, input.recordId, empty,
    () => ({ resource: input.resource, recordId: input.recordId }));
}

async function createLead(client: ZendeskSellClient, call: Call, input: CreateLeadInput): Promise<MutationAttempt<LeadMetadata>> {
  const operation = 'createLead';
  const fields = input && leadFields(input, true);
  if (!fields || !(hasText(input.lastName) || hasText(input.organizationName))) {
    return writeDefect(call, operation, emptyLead(), 'a last name or organization name and a nonnegative owner ID are required');
  }
  const payload = encodeFields(fields);
  if (!payload) return writeDefect(call, operation, emptyLead(), 'lead input could not be encoded');
  return limitedCreate(client, call, operation, '/leads', payload, emptyLead(), decodeLeadDocument, CreateLeadDefinition);
}

async function updateLead(client: ZendeskSellClient, call: Call, input: UpdateLeadInput): Promise<MutationAttempt<LeadMetadata>> {
  const operation = 'updateLead';
  const fields = input && leadFields(input, false);
  const payload = fields && Object.keys(fields).length && encodeFields(fields);
  if (!payload || !isPositiveID(input.leadId)) return writeDefect(call, operation, emptyLead(), 'positive lead ID and at least one valid field are required');
  return safeWrite(client, call, operation, 'PUT', `/leads/${input.leadId}`, input.leadId, emptyLead(), decodeLeadDocument, payload);
}

async function deleteLead(client: ZendeskSellClient, call: Call, input: DeleteLeadInput): Promise<MutationAttempt<DeleteLeadOutput>> {
  const operation = 'deleteLead';
  const empty = { leadId: '' };
  if (!isPositiveID(input?.leadId)) return writeDefect(call, operation, empty, 'positive lead ID is required');
  return safeWrite(client, call, operation, 'DELETE', `/leads/${input.leadId}`, input.leadId, empty, () => ({ leadId: input.leadId }));
}

async function limitedCreate<Output extends SellRecord | LeadMetadata>(
  client: ZendeskSellClient, call: Call, operation: string, path: string, payload: Uint8Array, empty: Output,
  decode: (document: unknown) => Output | undefined, definition: MutationDefinition,
): Promise<MutationAttempt<Output>> {
  const checkpointMessage = 'Zendesk Sell create dispatch checkpoint is unavailable';
  let fence: Fence;
  try {
    fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs ?? 30_000, {
      maxSends: call.maxSendsOverride ?? definitionMaxSends(definition),
    });
  } catch {
    return writeBranch(call, operation, 'defect', empty, 'LOCAL_DEFECT', 'dispatch fence could not be constructed');
  }
  const decision = fence.decide();
  const prior = decision.priorSendUpperBound ?? 0;
  if (decision.marker?.providerId && decision.marker.callId === call.id) {
    const providerId = decision.marker.providerId;
    const response = await client[requestProvider](call, 'GET', `${path}/${providerId}`);
    const value = response.status === 200 && !response.error && decode(exchangeDocument(response));
    return value ? newMutationBranch('created', value, receipt(call, providerId))
      : writeRetry(operation, 'AVAILABILITY', 'created record read-back is unavailable');
  }
  if (decision.kind === 'failClosed') return writeRetry(operation, 'AVAILABILITY', checkpointMessage);
  if (decision.kind === 'readBackRequired') {
    return newMutationUncertain(empty, failure(operation, 'TRANSPORT', 'an earlier Zendesk Sell create may have succeeded'), receipt(call));
  }

  let response: Exchange;
  try {
    response = await fence.dispatch(signal => client[requestProvider](call, 'POST', path, payload, signal));
    if (response.error === 'credential') {
      if (prior) return writeRetry(operation, 'AUTHENTICATION', 'created record read-back credentials are unavailable');
      await fence.recordNotSent();
      return writeBranch(call, operation, 'defect', empty, 'AUTHENTICATION', credentialMessage);
    }
    if (response.status === 429 || response.status === 503) {
      await fence.recordCanResend();
      return writeRetry(operation, 'RATE_LIMIT', 'Zendesk Sell deferred the create', response.retryAfterMs);
    }
    if ((response.status === 200 || response.status === 201) && !response.error) {
      const value = decode(exchangeDocument(response));
      if (value) {
        const providerId = String(value.id);
        try { await fence.recordProviderId(providerId); }
        catch { /* The provider already confirmed creation. */ }
        return newMutationBranch('created', value, receipt(call, providerId));
      }
    }
    if (prior === 0 && isDefiniteRefusal(response)) {
      await fence.recordCanResend();
      return writeBranch(call, operation, 'providerRejected', empty, 'PROVIDER_REJECTION', 'Zendesk Sell rejected the create');
    }
  } catch {
    return writeRetry(operation, 'AVAILABILITY', checkpointMessage);
  }
  return writeRetry(operation, 'TRANSPORT', 'Zendesk Sell create response is unconfirmed', response.retryAfterMs);
}

async function safeWrite<Output>(
  client: ZendeskSellClient, call: Call, operation: string, method: 'PUT' | 'DELETE', path: string, providerId: string,
  empty: Output, decode: (document: unknown) => Output | undefined, payload?: Uint8Array,
): Promise<MutationAttempt<Output>> {
  const response = await client[requestProvider](call, method, path, payload);
  const { status, error, retryAfterMs } = response;
  const isDelete = method === 'DELETE';
  const expectedStatus = isDelete ? 204 : 200;
  if (error === 'credential') return writeBranch(call, operation, 'defect', empty, 'AUTHENTICATION', credentialMessage);
  if ((error && (isDelete || error !== 'size')) || status === 408 || status === 429 || status >= 500) {
    return writeRetry(operation, 'TRANSPORT', 'Zendesk Sell write is temporarily unavailable', retryAfterMs);
  }
  if (status !== expectedStatus) {
    if (!isDefiniteRefusal(response)) return writeRetry(operation, 'AVAILABILITY', 'Zendesk Sell write outcome is unconfirmed', retryAfterMs);
    if (status === 404) return writeBranch(call, operation, 'notFound', empty, 'NOT_FOUND', 'record does not exist');
    return writeBranch(call, operation, 'providerRejected', empty, 'PROVIDER_REJECTION', 'Zendesk Sell rejected the write');
  }
  if (error) return writeRetry(operation, 'RESPONSE_TOO_LARGE', 'record response exceeded the configured limit');
  const value = decode(exchangeDocument(response));
  if (value === undefined) return writeRetry(operation, 'PROTOCOL', 'Zendesk Sell returned invalid record JSON');
  return newMutationBranch(isDelete ? 'deleted' : 'updated', value, receipt(call, providerId));
}

function isDefiniteRefusal(response: Exchange): boolean {
  if (response.error || ![400, 401, 403, 404, 411, 413, 414, 415, 422].includes(response.status)) return false;
  const document = exchangeDocument(response);
  return isObject(document) && !Object.hasOwn(document, 'id') &&
    (document.data == null) && typeof document.error === 'string' && document.error.length > 0;
}

function receipt(call: Call, providerObjectId?: string): ReceiptDraft {
  return { callId: call.id, provider: 'zendesk-sell', idempotencyKey: call.idempotencyKey, providerObjectId, observedAt: new Date().toISOString() };
}

function writeDefect<Output>(call: Call, operation: string, empty: Output, message: string): MutationAttempt<Output> {
  return writeBranch(call, operation, 'defect', empty, 'VALIDATION', message);
}

function writeBranch<Output>(
  call: Call, operation: string, branch: string, empty: Output, kind: Failure['kind'], message: string,
): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, receipt(call), failure(operation, kind, message));
}

function writeRetry<Output>(operation: string, kind: Failure['kind'], message: string, delay?: number): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind, message), delay);
}

function recordPayload(resource: string, fields: unknown, isCreate: boolean): Uint8Array | undefined {
  const allowedFields = recordFields.get(resource);
  if (!allowedFields || !isObject(fields)) return undefined;
  const names = Object.keys(fields);
  if (names.length < 1 || names.length > 32 || names.some(name => !allowedFields.has(name))) return undefined;
  if (isCreate) {
    if (resource === 'contacts' && !hasText(fields.last_name) && !hasText(fields.name)) return undefined;
    if (resource === 'deals' && !hasText(fields.name)) return undefined;
    if ((resource === 'tasks' || resource === 'notes') && !hasText(fields.content)) return undefined;
    if (resource === 'notes' && (!hasText(fields.resource_type) || !Object.hasOwn(fields, 'resource_id'))) return undefined;
  }
  return encodeFields(fields);
}

function hasText(value: unknown): boolean {
  return typeof value === 'string' && value.trim().length > 0;
}

function leadFields(input: CreateLeadInput | UpdateLeadInput, isCreate: boolean): Record<string, unknown> | undefined {
  const fields: Record<string, unknown> = {};
  const ownerId = input.ownerId;
  if (ownerId != null) {
    if (!Number.isSafeInteger(ownerId) || ownerId < (isCreate ? 0 : 1)) return undefined;
    if (ownerId !== 0) fields.owner_id = ownerId;
  }
  const textFields = {
    first_name: input.firstName, last_name: input.lastName, organization_name: input.organizationName,
    email: input.emailAddress, phone: input.phone, status: input.status,
  };
  for (const [name, value] of Object.entries(textFields)) {
    if (value == null) continue;
    if (typeof value !== 'string') return undefined;
    if (value !== '' || !isCreate) fields[name] = value;
  }
  return fields;
}

function encodeFields(fields: Record<string, unknown>): Uint8Array | undefined {
  try {
    const payload = JSON.stringify({ data: fields }, (_name, value: unknown) => {
      if (typeof value === 'number' && !Number.isFinite(value) || ['function', 'symbol', 'undefined'].includes(typeof value)) {
        throw new TypeError('record fields require JSON values');
      }
      return value;
    });
    return Buffer.from(payload);
  } catch { return undefined; }
}

function exchangeDocument(response: Exchange): unknown {
  return response.body && parseJSON(response.body);
}

function decodeLeadDocument(document: unknown): LeadMetadata | undefined {
  return decodeLead(isObject(document) ? document.data : undefined);
}

function decodeRecord(document: unknown, resource: string): SellRecord | undefined {
  const value = isObject(document) ? document.data : undefined;
  if (!isObject(value) || !isPositiveSafeInteger(value.id)) return undefined;
  const name = optionalString(value.name);
  const firstName = optionalString(value.first_name);
  const lastName = optionalString(value.last_name);
  const emailAddress = optionalString(value.email);
  const content = optionalString(value.content);
  const status = optionalString(value.status);
  const relatedResourceType = optionalString(value.resource_type);
  if (name === undefined || firstName === undefined || lastName === undefined || emailAddress === undefined ||
      content === undefined || status === undefined || relatedResourceType === undefined) return undefined;
  const completed = value.completed;
  if (completed != null && typeof completed !== 'boolean') return undefined;
  const relatedResourceId = value.resource_id;
  if (relatedResourceId != null && (typeof relatedResourceId !== 'number' || !Number.isSafeInteger(relatedResourceId))) return undefined;
  return {
    id: value.id, resource, name: name || `${firstName} ${lastName}`.trim() || undefined, emailAddress: emailAddress || undefined,
    content: content || undefined, status: status || undefined, relatedResourceType: relatedResourceType || undefined,
    completed: completed ?? undefined, relatedResourceId: relatedResourceId || undefined,
  };
}

/** List a page of Sell contacts, deals, tasks, or notes. */
export class ListRecordsOperation implements Query<ListRecordsInput, RecordsPage> {
  /** Bind the provider client. */ constructor(private readonly client: ZendeskSellClient) {}
  /** Return the manifest-generated operation definition. */ definition(): QueryDefinition { return ListRecordsDefinition; }
  /** List a page of Sell contacts, deals, tasks, or notes. */
  async invoke(call: Call, input: ListRecordsInput): Promise<QueryAttempt<RecordsPage>> {
    return listRecords(this.client, call, input);
  }
}

/** Read a Sell contact, deal, task, or note. */
export class GetRecordOperation implements Query<GetRecordInput, SellRecord> {
  /** Bind the provider client. */ constructor(private readonly client: ZendeskSellClient) {}
  /** Return the manifest-generated operation definition. */ definition(): QueryDefinition { return GetRecordDefinition; }
  /** Read a Sell contact, deal, task, or note. */
  async invoke(call: Call, input: GetRecordInput): Promise<QueryAttempt<SellRecord>> {
    return getRecord(this.client, call, input);
  }
}

/** Create a Sell contact, deal, task, or note. */
export class CreateRecordOperation implements Mutation<CreateRecordInput, SellRecord> {
  /** Bind the provider client. */ constructor(private readonly client: ZendeskSellClient) {}
  /** Return the manifest-generated operation definition. */ definition(): MutationDefinition { return CreateRecordDefinition; }
  /** Correlate retries of the same Dex call. */ idempotencyKey(callId: CallID): IdempotencyKey { return callId; }
  /** Create a Sell contact, deal, task, or note. */
  async invoke(call: Call, input: CreateRecordInput): Promise<MutationAttempt<SellRecord>> {
    return createRecord(this.client, call, input);
  }
}

/** Set fields on an existing Sell record. */
export class UpdateRecordOperation implements Mutation<UpdateRecordInput, SellRecord> {
  /** Bind the provider client. */ constructor(private readonly client: ZendeskSellClient) {}
  /** Return the manifest-generated operation definition. */ definition(): MutationDefinition { return UpdateRecordDefinition; }
  /** Correlate retries of the same Dex call. */ idempotencyKey(callId: CallID): IdempotencyKey { return callId; }
  /** Set fields on an existing Sell record. */
  async invoke(call: Call, input: UpdateRecordInput): Promise<MutationAttempt<SellRecord>> {
    return updateRecord(this.client, call, input);
  }
}

/** Delete an existing Sell record. */
export class DeleteRecordOperation implements Mutation<DeleteRecordInput, DeleteRecordOutput> {
  /** Bind the provider client. */ constructor(private readonly client: ZendeskSellClient) {}
  /** Return the manifest-generated operation definition. */ definition(): MutationDefinition { return DeleteRecordDefinition; }
  /** Correlate retries of the same Dex call. */ idempotencyKey(callId: CallID): IdempotencyKey { return callId; }
  /** Delete an existing Sell record. */
  async invoke(call: Call, input: DeleteRecordInput): Promise<MutationAttempt<DeleteRecordOutput>> {
    return deleteRecord(this.client, call, input);
  }
}

/** Create a Sell lead. */
export class CreateLeadOperation implements Mutation<CreateLeadInput, LeadMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: ZendeskSellClient) {}
  /** Return the manifest-generated operation definition. */ definition(): MutationDefinition { return CreateLeadDefinition; }
  /** Correlate retries of the same Dex call. */ idempotencyKey(callId: CallID): IdempotencyKey { return callId; }
  /** Create a Sell lead. */
  async invoke(call: Call, input: CreateLeadInput): Promise<MutationAttempt<LeadMetadata>> {
    return createLead(this.client, call, input);
  }
}

/** Set fields on an existing Sell lead. */
export class UpdateLeadOperation implements Mutation<UpdateLeadInput, LeadMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: ZendeskSellClient) {}
  /** Return the manifest-generated operation definition. */ definition(): MutationDefinition { return UpdateLeadDefinition; }
  /** Correlate retries of the same Dex call. */ idempotencyKey(callId: CallID): IdempotencyKey { return callId; }
  /** Set fields on an existing Sell lead. */
  async invoke(call: Call, input: UpdateLeadInput): Promise<MutationAttempt<LeadMetadata>> {
    return updateLead(this.client, call, input);
  }
}

/** Delete an existing Sell lead. */
export class DeleteLeadOperation implements Mutation<DeleteLeadInput, DeleteLeadOutput> {
  /** Bind the provider client. */ constructor(private readonly client: ZendeskSellClient) {}
  /** Return the manifest-generated operation definition. */ definition(): MutationDefinition { return DeleteLeadDefinition; }
  /** Correlate retries of the same Dex call. */ idempotencyKey(callId: CallID): IdempotencyKey { return callId; }
  /** Delete an existing Sell lead. */
  async invoke(call: Call, input: DeleteLeadInput): Promise<MutationAttempt<DeleteLeadOutput>> {
    return deleteLead(this.client, call, input);
  }
}
