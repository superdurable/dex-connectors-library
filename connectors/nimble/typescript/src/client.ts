// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { GetContactDefinition, ListContactIDsDefinition } from './generated/definitions.js';
import type { Config, ContactIDsPage, ContactMetadata, Credentials, GetContactInput, ListContactIDsInput } from './generated/models.js';

import {
  SearchContactIDsOperation,
  CreateContactOperation,
  UpdateContactOperation,
  DeleteContactOperation,
  ListContactNotesOperation,
  GetContactNoteOperation,
  CreateContactNoteOperation,
  UpdateContactNoteOperation,
  DeleteContactNoteOperation,
} from './resources.js';

export const emptyPage = (): ContactIDsPage => ({ ids: [], page: 0, pages: 0, perPage: 0, total: 0 });
export const emptyContact = (): ContactMetadata => ({ id: '', firstName: '', lastName: '', emailAddress: '' });
const userAgent = 'Dex Connector (https://superdurable.io)';

/** Optional transport dependency for provider tests and local Dex examples. */
export interface NimbleClientOptions {
  /** One bounded provider request sender. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface ProviderOutcome {
  body?: Uint8Array;
  branch?: string;
  failure?: Failure;
  retry?: boolean;
  retryAfterMs?: number;
}

/** Bounded provider response and local failure indicators. */
export interface NimbleResponse {
  /** Provider status, bounded body, and response headers when available. */ response?: ProviderResponse;
  /** Request credentials were unavailable. */ credentialsFailed?: boolean;
  /** Transport failed or the response could not be read within the bound. */ transportFailed?: boolean;
}

/** Authenticated Nimble CRM API v1 client with call-time credential resolution. */
export class NimbleClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate connection configuration without contacting Nimble. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: NimbleClientOptions = {}) {
    if (!credentials) throw new TypeError('Nimble credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl || 'https://app.nimble.com/api/v1');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('Nimble timeout is invalid');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Nimble response limit is invalid');
    this.sendRequest = options.send ?? sendProviderRequest;
  }

  /** Bind the contact page Query. */ listContactIDs(): ListContactIDsOperation { return new ListContactIDsOperation(this); }
  /** Bind the contact metadata Query. */ getContact(): GetContactOperation { return new GetContactOperation(this); }

  /** Search one page of Nimble contact IDs. */
  searchContactIDs(): SearchContactIDsOperation { return new SearchContactIDsOperation(this); }

  /** Create a person contact in Nimble. */
  createContact(): CreateContactOperation { return new CreateContactOperation(this); }

  /** Replace the fields of a Nimble contact. */
  updateContact(): UpdateContactOperation { return new UpdateContactOperation(this); }

  /** Delete a contact without the force option. */
  deleteContact(): DeleteContactOperation { return new DeleteContactOperation(this); }

  /** List one page of notes attached to a contact. */
  listContactNotes(): ListContactNotesOperation { return new ListContactNotesOperation(this); }

  /** Read one Nimble contact note. */
  getContactNote(): GetContactNoteOperation { return new GetContactNoteOperation(this); }

  /** Write a note attached to one or more contacts. */
  createContactNote(): CreateContactNoteOperation { return new CreateContactNoteOperation(this); }

  /** Replace a Nimble contact note and its associations. */
  updateContactNote(): UpdateContactNoteOperation { return new UpdateContactNoteOperation(this); }

  /** Delete a Nimble contact note. */
  deleteContactNote(): DeleteContactNoteOperation { return new DeleteContactNoteOperation(this); }

  /** Send one read and classify transport, HTTP, and response-size outcomes. */
  async exchange(call: Call, operation: string, path: string, hasNotFound: boolean): Promise<ProviderOutcome> {
    const result = await this.send(call, 'GET', path);
    if (result.credentialsFailed) return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable or invalid') };
    if (result.transportFailed && !result.response) return { retry: true, failure: failure(operation, 'TRANSPORT', 'Nimble request failed') };
    const response = result.response!;
    const status = response.status;
    const retryAfter = parseRetryAfter(headerValue(response.headers['retry-after']));
    if (status === 429) return { retry: true, retryAfterMs: retryAfter, failure: failure(operation, 'RATE_LIMIT', 'Nimble rate limited the request') };
    if (status === 408 || status >= 500) return { retry: true, retryAfterMs: retryAfter, failure: failure(operation, 'AVAILABILITY', 'Nimble is temporarily unavailable') };
    if (status === 404 && hasNotFound) return { branch: 'notFound', failure: failure(operation, 'NOT_FOUND', 'Nimble did not find the resource') };
    if (status !== 200) return { branch: 'providerRejected', failure: failure(operation, 'PROVIDER_REJECTION', `Nimble rejected HTTP ${status}`) };
    if (result.transportFailed) return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'Nimble response exceeded the configured limit') };
    return { body: response.body };
  }
  /** Make a bounded provider request with call-time authentication. */
  async send(call: Call, method: string, path: string, payload?: object, signal?: AbortSignal): Promise<NimbleResponse> {
    let apiKey: string;
    try {
      const resolved = await this.credentials.resolve(call, signal ?? call.context.cancellationSignal);
      apiKey = resolved.apiKey instanceof SecretString ? resolved.apiKey.reveal() : '';
    } catch {
      return { credentialsFailed: true };
    }
    if (!isHeaderSafeCredential(apiKey)) return { credentialsFailed: true };
    const request: ProviderRequest = {
      url: `${this.baseUrl}${path}`, method,
      headers: {
        Accept: 'application/json', Authorization: `Bearer ${apiKey}`, 'User-Agent': userAgent,
        ...(payload ? { 'Content-Type': 'application/json' } : {}),
      },
      ...(payload ? { body: Buffer.from(JSON.stringify(payload)) } : {}),
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseUrl.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: signal ?? call.context.cancellationSignal,
    };
    try {
      const response = await this.sendRequest(request);
      return response.body.length <= this.maxResponseBytes
        ? { response }
        : { transportFailed: true, response: { ...response, body: new Uint8Array() } };
    } catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        return {
          response: { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() },
          transportFailed: true,
        };
      }
      return { transportFailed: true };
    }
  }

}

/** List Nimble contact IDs with provider pagination metadata. */
export class ListContactIDsOperation implements Query<ListContactIDsInput, ContactIDsPage> {
  /** Bind the provider client. */ constructor(private readonly client: NimbleClient) {}
  /** Return the manifest-generated operation definition. */ definition(): QueryDefinition { return ListContactIDsDefinition; }
  /** Read one bounded contact ID page. */
  async invoke(call: Call, input: ListContactIDsInput): Promise<QueryAttempt<ContactIDsPage>> {
    if (!input || !Number.isSafeInteger(input.page) || input.page < 1 || !Number.isSafeInteger(input.perPage) || input.perPage < 1 || input.perPage > 100) return terminal('listContactIDs', 'defect', 'VALIDATION', 'contact page number or size is invalid', emptyPage());
    const result = await this.client.exchange(call, 'listContactIDs', `/contacts/ids?page=${input.page}&per_page=${input.perPage}`, false);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyPage(), {}, result.failure);
    const value = decodeContactIDsPage(parseJSON(result.body!));
    return value ? newQueryBranch('listed', value) : invalid('listContactIDs', emptyPage());
  }
}

/** Read one Nimble contact's identity without custom fields. */
export class GetContactOperation implements Query<GetContactInput, ContactMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: NimbleClient) {}
  /** Return the manifest-generated operation definition. */ definition(): QueryDefinition { return GetContactDefinition; }
  /** Validate the contact ID and read its selected fields. */
  async invoke(call: Call, input: GetContactInput): Promise<QueryAttempt<ContactMetadata>> {
    if (!input || !isContactID(input.contactId)) return terminal('getContact', 'defect', 'VALIDATION', 'contact ID must be a 24-character hexadecimal identifier', emptyContact());
    const result = await this.client.exchange(call, 'getContact', `/contact/${input.contactId}`, true);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyContact(), {}, result.failure);
    const value = decodeContact(parseJSON(result.body!), input.contactId);
    return value ? newQueryBranch('found', value) : invalid('getContact', emptyContact());
  }
}

export function isContactID(value: unknown): value is string { return typeof value === 'string' && /^[0-9a-fA-F]{24}$/.test(value); }
export function validFieldValues(value: unknown): boolean { return value === null || Array.isArray(value) && value.every(item => item === null || isObject(item) && (item.value === undefined || item.value === null || typeof item.value === 'string')); }
export function firstFieldValue(value: unknown): string { if (!Array.isArray(value) || value.length === 0 || !isObject(value[0])) return ''; return typeof value[0].value === 'string' ? value[0].value : ''; }
function isPositiveSafeInteger(value: unknown): value is number { return typeof value === 'number' && Number.isSafeInteger(value) && value > 0; }
function isNonnegativeSafeInteger(value: unknown): value is number { return typeof value === 'number' && Number.isSafeInteger(value) && value >= 0; }
export function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { provider: 'nimble', operation, kind, message }; }
export function terminal<Output>(operation: string, branch: string, kind: Failure['kind'], message: string, empty: Output): QueryAttempt<Output> { return newQueryBranch(branch, empty, {}, failure(operation, kind, message)); }
export function invalid<Output>(operation: string, empty: Output): QueryAttempt<Output> { return terminal(operation, 'invalidResponse', 'PROTOCOL', 'Nimble returned invalid JSON', empty); }
export function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
export function parseJSON(body: Uint8Array): unknown { try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; } }
export function headerValue(value: string | string[] | undefined): string { return Array.isArray(value) ? value[0] ?? '' : value ?? ''; }

type PageMetadata = Pick<ContactIDsPage, 'page' | 'pages' | 'perPage' | 'total'>;

export function readPage(document: unknown): { resources: unknown[]; metadata: PageMetadata } | undefined {
  if (!isObject(document) || !isObject(document.meta) || !Array.isArray(document.resources)) return undefined;
  const { page, pages = 0, per_page: perPage, total = 0 } = document.meta;
  if (!isPositiveSafeInteger(page) || !isNonnegativeSafeInteger(pages) ||
      !isPositiveSafeInteger(perPage) || !isNonnegativeSafeInteger(total)) return undefined;
  return { resources: document.resources, metadata: { page, pages, perPage, total } };
}

export function decodeContactIDsPage(document: unknown): ContactIDsPage | undefined {
  const page = readPage(document);
  if (!page || !page.resources.every(isContactID)) return undefined;
  return { ids: page.resources, ...page.metadata };
}

export function decodeContact(document: unknown, contactId: string): ContactMetadata | undefined {
  if (!isObject(document) || !Array.isArray(document.resources) || document.resources.length !== 1) return undefined;
  const contact: unknown = document.resources[0];
  if (!isObject(contact) || !isContactID(contact.id) || contact.id.toLowerCase() !== contactId.toLowerCase()) return undefined;
  return contactMetadata(contact, contact.id, false);
}

export function contactMetadata(
  document: Record<string, unknown>, id: string, hasModifier: boolean,
): ContactMetadata | undefined {
  if (document.fields != null && !isObject(document.fields)) return undefined;
  const fields = isObject(document.fields) ? document.fields : {};
  if (!Object.values(fields).every(validFieldValues)) return undefined;
  if (hasModifier && Object.values(fields).some(values => Array.isArray(values) && values.some(field =>
    isObject(field) && field.modifier != null && typeof field.modifier !== 'string'))) return undefined;
  return {
    id,
    firstName: firstFieldValue(fields['first name']),
    lastName: firstFieldValue(fields['last name']),
    emailAddress: firstFieldValue(fields.email),
  };
}
