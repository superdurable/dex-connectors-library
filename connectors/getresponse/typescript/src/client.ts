// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { isIP } from 'node:net';
import { SecretString, definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, type Mutation, type MutationAttempt, type MutationDefinition, type ReceiptDraft, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderStalledError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { CheckpointError, InsufficientTimeError, newFence } from '@superdurable/connectors-sdk/singledispatch';
import { CreateContactDefinition, DeleteContactDefinition, GetContactDefinition, ListContactsDefinition, UpdateContactDefinition } from './generated/definitions.js';
import type { Config, ContactMetadata, ContactsPage, CreateContactInput, CreateContactOutput, Credentials, DeleteContactInput, DeleteContactOutput, GetContactInput, ListContactsInput, UpdateContactInput } from './generated/models.js';

const contactIdPattern = /^[A-Za-z0-9]{1,64}$/;
const emptyContacts = (): ContactsPage => ({ contacts: [], page: 0, perPage: 0 });
const emptyContact = (): ContactMetadata => ({ contactId: '', email: '', name: '' });

/** Optional transport dependency for provider tests and local Dex examples. */
export interface GetResponseClientOptions {
  /** One bounded provider request sender. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface ProviderOutcome {
  body?: Uint8Array;
  branch?: string;
  failure?: Failure;
  retry?: boolean;
  retryAfterMs?: number;
}

interface WriteResponse {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'body' | 'request';
  isProvablyNotSent?: boolean;
}

/** Authenticated GetResponse SMB API client with call-time API Key resolution. */
export class GetResponseClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate account configuration without contacting GetResponse. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: GetResponseClientOptions = {}) {
    if (!credentials) throw new TypeError('GetResponse credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl || 'https://api.getresponse.com/v3');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('GetResponse timeout is invalid');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('GetResponse response limit is invalid');
    this.sendRequest = options.send ?? sendProviderRequest;
  }

  /** Bind the contact page Query. */ listContacts(): ListContactsOperation { return new ListContactsOperation(this); }
  /** Bind the contact metadata Query. */ getContact(): GetContactOperation { return new GetContactOperation(this); }

  /** Bind the bounded contact creation Mutation. */
  createContact(): CreateContactOperation { return new CreateContactOperation(this); }
  /** Bind the absolute contact replacement Mutation. */
  updateContact(): UpdateContactOperation { return new UpdateContactOperation(this); }
  /** Bind the repeat-safe contact deletion Mutation. */
  deleteContact(): DeleteContactOperation { return new DeleteContactOperation(this); }

  /** Resolve the header-safe key for one attempt, or return a blank key when unavailable. */
  async resolveAPIKey(call: Call): Promise<string> {
    try {
      const resolved = await this.credentials.resolve(call, call.context.cancellationSignal);
      const apiKey = resolved.apiKey instanceof SecretString ? resolved.apiKey.reveal() : '';
      return isHeaderSafeCredential(apiKey) ? apiKey : '';
    } catch { return ''; }
  }

  /** Send one bounded authenticated write and retain status metadata when the body is unreadable. */
  async writeWithKey(apiKey: string, method: 'POST' | 'DELETE', path: string, signal: AbortSignal, body?: Uint8Array): Promise<WriteResponse> {
    try {
      const response = await this.sendAuthenticated(apiKey, method, path, signal, body);
      const retryAfterMs = parseRetryAfter(headerValue(response.headers['retry-after']));
      if (response.body.length > this.maxResponseBytes)
        return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'body' };
      return { status: response.status, body: response.body, retryAfterMs };
    } catch (error) {
      if ((error instanceof BodyTooLargeError || error instanceof ProviderTransportError || error instanceof ProviderStalledError) && error.status !== undefined) {
        const retryAfterMs = parseRetryAfter(headerValue(error.headers?.['retry-after']));
        return { status: error.status, body: new Uint8Array(), retryAfterMs, error: 'body' };
      }
      return {
        status: 0, body: new Uint8Array(), retryAfterMs: 0, error: 'request',
        isProvablyNotSent: error instanceof ProviderTransportError && error.isProvablyNotSent,
      };
    }
  }

  private sendAuthenticated(apiKey: string, method: string, path: string, signal: AbortSignal, body?: Uint8Array): Promise<ProviderResponse> {
    return this.sendRequest({
      url: `${this.baseUrl}${path}`, method,
      headers: {
        Accept: 'application/json', 'X-Auth-Token': `api-key ${apiKey}`,
        ...(body ? { 'Content-Type': 'application/json' } : {}),
      },
      ...(body ? { body } : {}),
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseUrl.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal,
    });
  }

  /** Send one read and classify transport, HTTP, and response-size outcomes. */
  async exchange(call: Call, operation: string, path: string, hasNotFound: boolean): Promise<ProviderOutcome> {
    const apiKey = await this.resolveAPIKey(call);
    if (!apiKey) return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable or invalid') };
    let response: ProviderResponse;
    try { response = await this.sendAuthenticated(apiKey, 'GET', path, call.context.cancellationSignal); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        if (response.status === 200) return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'GetResponse response exceeded the configured limit') };
      } else return { retry: true, failure: failure(operation, 'TRANSPORT', 'GetResponse request failed') };
    }
    const status = response.status;
    const retryAfter = parseRetryAfter(headerValue(response.headers['retry-after']));
    if (status === 429) {
      const reset = Number(headerValue(response.headers['x-ratelimit-reset'] ?? response.headers['X-RateLimit-Reset']));
      const delay = retryAfter || (Number.isSafeInteger(reset) && reset > 0 ? reset * 1000 : 0);
      return { retry: true, retryAfterMs: delay, failure: failure(operation, 'RATE_LIMIT', 'GetResponse rate limited the request') };
    }
    if (status === 408 || status >= 500) return { retry: true, retryAfterMs: retryAfter, failure: failure(operation, 'AVAILABILITY', 'GetResponse is temporarily unavailable') };
    if (status === 404 && hasNotFound) return { branch: 'notFound', failure: failure(operation, 'NOT_FOUND', 'GetResponse did not find the resource') };
    if (status !== 200) return { branch: 'providerRejected', failure: failure(operation, 'PROVIDER_REJECTION', `GetResponse rejected HTTP ${status}`) };
    if (response.body.length > this.maxResponseBytes) return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'GetResponse response exceeded the configured limit') };
    return { body: response.body };
  }
}

/** List one page of contacts accessible to the API user. */
export class ListContactsOperation implements Query<ListContactsInput, ContactsPage> {
  /** Bind the provider client. */ constructor(private readonly client: GetResponseClient) {}
  /** Return the generated operation definition. */ definition(): QueryDefinition { return ListContactsDefinition; }
  /** Validate pagination and read contact metadata. */
  async invoke(call: Call, input: ListContactsInput): Promise<QueryAttempt<ContactsPage>> {
    const page = input.page || 1;
    const perPage = input.perPage || 20;
    if (!isNonnegativeInteger(input.page ?? 0) || !isNonnegativeInteger(input.perPage ?? 0) || perPage > 1000) return terminal('listContacts', 'defect', 'VALIDATION', 'page or perPage is invalid', emptyContacts());
    const result = await this.client.exchange(call, 'listContacts', `/contacts?page=${page}&perPage=${perPage}`, false);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyContacts(), {}, result.failure);
    const document = parseJSON(result.body!);
    if (!Array.isArray(document)) return invalid('listContacts', emptyContacts());
    const contacts: ContactMetadata[] = [];
    for (const item of document) {
      if (!isContact(item)) return invalid('listContacts', emptyContacts());
      contacts.push(contactMetadata(item));
    }
    return newQueryBranch('listed', { contacts, page, perPage });
  }
}

/** Read one contact without embedded custom fields. */
export class GetContactOperation implements Query<GetContactInput, ContactMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: GetResponseClient) {}
  /** Return the generated operation definition. */ definition(): QueryDefinition { return GetContactDefinition; }
  /** Validate the contact ID and read its metadata. */
  async invoke(call: Call, input: GetContactInput): Promise<QueryAttempt<ContactMetadata>> {
    if (!isContactId(input.contactId)) return terminal('getContact', 'defect', 'VALIDATION', 'contact ID must be alphanumeric', emptyContact());
    const result = await this.client.exchange(call, 'getContact', `/contacts/${input.contactId}`, true);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyContact(), {}, result.failure);
    const document = parseJSON(result.body!);
    if (!isContact(document)) return invalid('getContact', emptyContact());
    return newQueryBranch('found', contactMetadata(document));
  }
}

function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { provider: 'getresponse', operation, kind, message }; }
function terminal<Output>(operation: string, branch: string, kind: Failure['kind'], message: string, empty: Output): QueryAttempt<Output> { return newQueryBranch(branch, empty, {}, failure(operation, kind, message)); }
function invalid<Output>(operation: string, empty: Output): QueryAttempt<Output> { return terminal(operation, 'invalidResponse', 'PROTOCOL', 'GetResponse returned invalid JSON', empty); }
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function isContactId(value: unknown): value is string { return typeof value === 'string' && contactIdPattern.test(value); }
function isNonnegativeInteger(value: unknown): value is number { return typeof value === 'number' && Number.isSafeInteger(value) && value >= 0; }
function isContact(value: unknown): value is Record<string, string | null> { return isObject(value) && isContactId(value.contactId) && typeof value.email === 'string' && value.email.length > 0 && (value.name === undefined || value.name === null || typeof value.name === 'string'); }
function contactMetadata(value: Record<string, string | null>): ContactMetadata { return { contactId: value.contactId ?? '', email: value.email ?? '', name: value.name ?? '' }; }
function parseJSON(body: Uint8Array): unknown { try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; } }
function headerValue(value: string | string[] | undefined): string { return Array.isArray(value) ? value[0] ?? '' : value ?? ''; }

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

/** Queue a contact for processing with a durable send cap. */
export class CreateContactOperation implements Mutation<CreateContactInput, CreateContactOutput> {
  /** Bind the GetResponse client. */
  constructor(private readonly client: GetResponseClient) {}
  /** Return the generated create contract. */
  definition(): MutationDefinition { return CreateContactDefinition; }
  /** Correlate possible sends using the stable Dex Call ID. */
  idempotencyKey(callId: string): string { return callId; }

  /** Validate input, then dispatch one bounded contact-creation attempt. */
  async invoke(call: Call, input: CreateContactInput): Promise<MutationAttempt<CreateContactOutput>> {
    const operation = 'createContact';
    const empty = { email: '', campaignId: '' };
    if (!isBareEmail(input.email) || !isContactId(input.campaignId) || !isValidName(input.name ?? ''))
      return writeBranch(operation, 'defect', empty, 'VALIDATION', 'email, list token, or name is invalid');
    const maxSends = definitionMaxSends(CreateContactDefinition);
    let fence: ReturnType<typeof newFence>;
    try { fence = newFence(call, 30_000, { maxSends }); }
    catch { return writeBranch(operation, 'defect', empty, 'LOCAL_DEFECT', 'dispatch fence is unavailable'); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return writeRetry(operation, 'AVAILABILITY', 'contact dispatch checkpoint is unreadable');
    const output = { email: input.email, campaignId: input.campaignId };
    if (decision.kind === 'readBackRequired')
      return uncertainCreate(output, 'an earlier contact request cannot be confirmed by a request-specific marker');
    const apiKey = await this.client.resolveAPIKey(call);
    const priorSends = decision.priorSendUpperBound ?? 0;
    if (!apiKey) {
      if (priorSends) return uncertainCreate(output, 'an earlier contact request may have been accepted; credentials are unavailable');
      try { await fence.recordNotSent(); }
      catch { return writeRetry(operation, 'AVAILABILITY', 'credential checkpoint is unavailable'); }
      return writeBranch(operation, 'defect', empty, 'AUTHENTICATION', 'connection credentials are unavailable or invalid');
    }
    const body = Buffer.from(JSON.stringify({
      email: input.email, name: input.name ?? '', campaign: { campaignId: input.campaignId },
    }));
    const canResend = priorSends + 1 < (call.maxSendsOverride ?? maxSends);
    let response: WriteResponse;
    try {
      response = await fence.dispatch(signal => this.client.writeWithKey(apiKey, 'POST', '/contacts', signal, body));
    } catch (error) {
      if (error instanceof CheckpointError || error instanceof InsufficientTimeError ||
          error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError))
        return writeRetry(operation, 'AVAILABILITY', 'contact request was not dispatched');
      return retryCreateOrUncertain(output, canResend, 'contact creation outcome is unknown', 0);
    }
    if (response.status === 429 || response.status === 503 || response.isProvablyNotSent) {
      try { await fence.recordCanResend(); }
      catch { return writeRetry(operation, 'AVAILABILITY', 'retry checkpoint is unavailable'); }
      if (response.isProvablyNotSent) return writeRetry(operation, 'TRANSPORT', 'GetResponse request failed before sending');
      return writeRetry(operation, response.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY',
        'GetResponse asked to retry contact creation', response.retryAfterMs);
    }
    if (response.error || response.status === 408 || response.status >= 500)
      return retryCreateOrUncertain(output, canResend, 'contact creation outcome is unknown', response.retryAfterMs);
    if (response.status === 201 || response.status === 202) return newMutationBranch('accepted', output, writeReceipt(call));
    if (!isDefiniteRefusal(response))
      return retryCreateOrUncertain(output, canResend, 'contact response does not prove refusal', response.retryAfterMs);
    if (priorSends)
      return retryCreateOrUncertain(output, canResend, 'a previous contact request may have been accepted', response.retryAfterMs);
    try { await fence.recordCanResend(); }
    catch { return writeRetry(operation, 'AVAILABILITY', 'contact refusal checkpoint is unavailable'); }
    return writeBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION', `GetResponse rejected HTTP ${response.status}`);
  }
}

/** Replace the supplied fields of an existing contact. */
export class UpdateContactOperation implements Mutation<UpdateContactInput, ContactMetadata> {
  /** Bind the GetResponse client. */
  constructor(private readonly client: GetResponseClient) {}
  /** Return the generated update contract. */
  definition(): MutationDefinition { return UpdateContactDefinition; }
  /** Use the stable Dex Call ID for the update receipt. */
  idempotencyKey(callId: string): string { return callId; }

  /** Replace fields with one POST and validate the returned metadata. */
  async invoke(call: Call, input: UpdateContactInput): Promise<MutationAttempt<ContactMetadata>> {
    const operation = 'updateContact';
    const empty = emptyContact();
    const { contactId, name = '', email = '' } = input;
    if (!isContactId(contactId) || !(email || name) || !isValidName(name))
      return writeBranch(operation, 'defect', empty, 'VALIDATION', 'contact ID and at least one valid field are required');
    if (email && !isBareEmail(email))
      return writeBranch(operation, 'defect', empty, 'VALIDATION', 'email is invalid');
    const apiKey = await this.client.resolveAPIKey(call);
    if (!apiKey) return writeBranch(operation, 'defect', empty, 'AUTHENTICATION', 'connection credentials are unavailable or invalid');
    const payload = Buffer.from(JSON.stringify({ ...(email ? { email } : {}), ...(name ? { name } : {}) }));
    const response = await this.client.writeWithKey(apiKey, 'POST', `/contacts/${contactId}`, call.context.cancellationSignal, payload);
    const failed = classifyWriteFailure(operation, response, empty, 200);
    if (failed) return failed;
    if (response.error) return writeRetry(operation, 'PROTOCOL', 'GetResponse returned an invalid response');
    const value = parseJSON(response.body);
    if (!isContact(value) || value.contactId !== contactId)
      return writeRetry(operation, 'PROTOCOL', 'GetResponse returned invalid contact JSON');
    const contact = contactMetadata(value);
    return newMutationBranch('updated', contact, writeReceipt(call, contact.contactId));
  }
}

/** Remove one contact by stable GetResponse ID. */
export class DeleteContactOperation implements Mutation<DeleteContactInput, DeleteContactOutput> {
  /** Bind the GetResponse client. */
  constructor(private readonly client: GetResponseClient) {}
  /** Return the generated deletion contract. */
  definition(): MutationDefinition { return DeleteContactDefinition; }
  /** Use the stable Dex Call ID for the deletion receipt. */
  idempotencyKey(callId: string): string { return callId; }

  /** Delete one contact and confirm the HTTP 204. */
  async invoke(call: Call, input: DeleteContactInput): Promise<MutationAttempt<DeleteContactOutput>> {
    const operation = 'deleteContact';
    const empty = { contactId: '' };
    if (!isContactId(input.contactId)) return writeBranch(operation, 'defect', empty, 'VALIDATION', 'contact ID is invalid');
    const apiKey = await this.client.resolveAPIKey(call);
    if (!apiKey) return writeBranch(operation, 'defect', empty, 'AUTHENTICATION', 'connection credentials are unavailable or invalid');
    const response = await this.client.writeWithKey(apiKey, 'DELETE', `/contacts/${input.contactId}`, call.context.cancellationSignal);
    const failed = classifyWriteFailure(operation, response, empty, 204);
    if (failed) return failed;
    return newMutationBranch('deleted', { contactId: input.contactId }, writeReceipt(call, input.contactId));
  }
}

function classifyWriteFailure<Output>(operation: string, response: WriteResponse, empty: Output, expectedStatus: number): MutationAttempt<Output> | undefined {
  if (response.error === 'request') return writeRetry(operation, 'TRANSPORT', 'GetResponse request failed');
  if (response.status === 408 || response.status === 429 || response.status >= 500)
    return writeRetry(operation, 'AVAILABILITY', 'GetResponse is temporarily unavailable', response.retryAfterMs);
  if (response.status === expectedStatus) return undefined;
  if (response.error || !isDefiniteRefusal(response))
    return writeRetry(operation, 'AVAILABILITY', 'contact response does not prove refusal', response.retryAfterMs);
  if (response.status === 404) return writeBranch(operation, 'notFound', empty, 'NOT_FOUND', 'contact was not found');
  return writeBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION', `GetResponse rejected HTTP ${response.status}`);
}

function isDefiniteRefusal(response: WriteResponse): boolean {
  if (!refusalStatuses.has(response.status)) return false;
  const value = parseJSON(response.body);
  return isObject(value) && value.contactId == null && typeof value.codeDescription === 'string' &&
    value.codeDescription !== '' && typeof value.message === 'string' && value.message !== '';
}

function isBareEmail(value: string): boolean {
  const parts = value.split('@');
  if (parts.length !== 2 || !parts[0] || !parts[1] || Buffer.from(value).toString('utf8') !== value) return false;
  const [local, domain] = parts as [string, string];
  // Go requires ParseAddress to return the unchanged bare address.
  if (!isDotAtom(local)) return false;
  if (domain.startsWith('[') && domain.endsWith(']') && !domain.includes('%')) return isIP(domain.slice(1, -1)) !== 0;
  return isDotAtom(domain);
}

const mailboxSpecials = new Set(['(', ')', '<', '>', '[', ']', ':', ';', '@', '\\', ',', '"']);

function isDotAtom(value: string): boolean {
  return !value.startsWith('.') && !value.endsWith('.') && !value.includes('..') &&
    [...value].every(character => character > ' ' && character.charCodeAt(0) !== 127 && !mailboxSpecials.has(character));
}

function isValidName(value: string): boolean {
  return Buffer.byteLength(value) <= 128 && Buffer.from(value).toString('utf8') === value;
}

function writeBranch<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind'], message: string): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, {}, failure(operation, kind, message));
}

function writeRetry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind, message), delay);
}

function retryCreateOrUncertain(output: CreateContactOutput, canResend: boolean, message: string, delay: number): MutationAttempt<CreateContactOutput> {
  return canResend ? writeRetry('createContact', 'AVAILABILITY', message, delay) : uncertainCreate(output, message);
}

function uncertainCreate(output: CreateContactOutput, message: string): MutationAttempt<CreateContactOutput> {
  return newMutationUncertain(output, failure('createContact', 'TRANSPORT', message));
}

function writeReceipt(call: Call, contactId = ''): ReceiptDraft {
  return {
    callId: call.id, provider: 'getresponse',
    ...(call.idempotencyKey ? { idempotencyKey: call.idempotencyKey } : {}),
    ...(contactId ? { providerObjectId: contactId } : {}),
  };
}
