// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { GetContactDefinition, ListContactViewsDefinition } from './generated/definitions.js';
import type { Config, ContactMetadata, ContactViewMetadata, ContactViews, Credentials, GetContactInput, ListContactViewsInput } from './generated/models.js';

import * as limited from './limited.js';
import * as mutations from './mutations.js';
import * as queries from './queries.js';

const emptyViews = (): ContactViews => ({ views: [] });
const emptyContact = (): ContactMetadata => ({ id: 0, firstName: '', lastName: '', emailAddress: '' });
const userAgent = 'Dex Connector (https://superdurable.io)';

/** Optional transport dependency for provider tests and local Dex examples. */
export interface FreshsalesClientOptions {
  /** One bounded provider request sender. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface ProviderOutcome {
  body?: Uint8Array;
  branch?: string;
  failure?: Failure;
  retry?: boolean;
  retryAfterMs?: number;
}

interface FreshsalesResponse {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'interrupted' | 'oversized';
}


/** Authenticated Freshsales CRM API client with call-time credential resolution. */
export class FreshsalesClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate connection configuration without contacting Freshsales. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: FreshsalesClientOptions = {}) {
    if (!credentials) throw new TypeError('Freshsales credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl);
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('Freshsales timeout is invalid');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('Freshsales response limit is invalid');
    this.sendRequest = options.send ?? sendProviderRequest;
  }

  /** Bind the contact view Query. */ listContactViews(): ListContactViewsOperation { return new ListContactViewsOperation(this); }
  /** Bind the contact metadata Query. */ getContact(): GetContactOperation { return new GetContactOperation(this); }

  /** Bind the listContacts Query. */ listContacts(): queries.ListContactsOperation { return new queries.ListContactsOperation(this); }
  /** Bind the listAccountViews Query. */ listAccountViews(): queries.ListAccountViewsOperation { return new queries.ListAccountViewsOperation(this); }
  /** Bind the getAccount Query. */ getAccount(): queries.GetAccountOperation { return new queries.GetAccountOperation(this); }
  /** Bind the listAccounts Query. */ listAccounts(): queries.ListAccountsOperation { return new queries.ListAccountsOperation(this); }
  /** Bind the listDealViews Query. */ listDealViews(): queries.ListDealViewsOperation { return new queries.ListDealViewsOperation(this); }
  /** Bind the getDeal Query. */ getDeal(): queries.GetDealOperation { return new queries.GetDealOperation(this); }
  /** Bind the listDeals Query. */ listDeals(): queries.ListDealsOperation { return new queries.ListDealsOperation(this); }
  /** Bind the getAppointment Query. */ getAppointment(): queries.GetAppointmentOperation { return new queries.GetAppointmentOperation(this); }
  /** Bind the listAppointments Query. */ listAppointments(): queries.ListAppointmentsOperation { return new queries.ListAppointmentsOperation(this); }
  /** Bind the getSalesActivity Query. */ getSalesActivity(): queries.GetSalesActivityOperation { return new queries.GetSalesActivityOperation(this); }
  /** Bind the listSalesActivities Query. */ listSalesActivities(): queries.ListSalesActivitiesOperation { return new queries.ListSalesActivitiesOperation(this); }

  /** Bind the updateContact Mutation. */ updateContact(): mutations.UpdateContactOperation { return new mutations.UpdateContactOperation(this); }
  /** Bind the deleteContact Mutation. */ deleteContact(): mutations.DeleteContactOperation { return new mutations.DeleteContactOperation(this); }
  /** Bind the updateAccount Mutation. */ updateAccount(): mutations.UpdateAccountOperation { return new mutations.UpdateAccountOperation(this); }
  /** Bind the deleteAccount Mutation. */ deleteAccount(): mutations.DeleteAccountOperation { return new mutations.DeleteAccountOperation(this); }
  /** Bind the updateDeal Mutation. */ updateDeal(): mutations.UpdateDealOperation { return new mutations.UpdateDealOperation(this); }
  /** Bind the deleteDeal Mutation. */ deleteDeal(): mutations.DeleteDealOperation { return new mutations.DeleteDealOperation(this); }
  /** Bind the updateNote Mutation. */ updateNote(): mutations.UpdateNoteOperation { return new mutations.UpdateNoteOperation(this); }
  /** Bind the deleteNote Mutation. */ deleteNote(): mutations.DeleteNoteOperation { return new mutations.DeleteNoteOperation(this); }
  /** Bind the updateAppointment Mutation. */ updateAppointment(): mutations.UpdateAppointmentOperation { return new mutations.UpdateAppointmentOperation(this); }
  /** Bind the deleteAppointment Mutation. */ deleteAppointment(): mutations.DeleteAppointmentOperation { return new mutations.DeleteAppointmentOperation(this); }
  /** Bind the updateSalesActivity Mutation. */ updateSalesActivity(): mutations.UpdateSalesActivityOperation { return new mutations.UpdateSalesActivityOperation(this); }
  /** Bind the deleteSalesActivity Mutation. */ deleteSalesActivity(): mutations.DeleteSalesActivityOperation { return new mutations.DeleteSalesActivityOperation(this); }

  /** Bind the createContact Mutation. */ createContact(): limited.CreateContactOperation { return new limited.CreateContactOperation(this); }
  /** Bind the createAccount Mutation. */ createAccount(): limited.CreateAccountOperation { return new limited.CreateAccountOperation(this); }
  /** Bind the createDeal Mutation. */ createDeal(): limited.CreateDealOperation { return new limited.CreateDealOperation(this); }
  /** Bind the createNote Mutation. */ createNote(): limited.CreateNoteOperation { return new limited.CreateNoteOperation(this); }
  /** Bind the createAppointment Mutation. */ createAppointment(): limited.CreateAppointmentOperation { return new limited.CreateAppointmentOperation(this); }
  /** Bind the createSalesActivity Mutation. */ createSalesActivity(): limited.CreateSalesActivityOperation { return new limited.CreateSalesActivityOperation(this); }

  /** Send one read and classify transport, HTTP, and response-size outcomes. */
  async exchange(call: Call, operation: string, path: string, hasNotFound: boolean): Promise<ProviderOutcome> {
    const { status, retryAfterMs, body, error } = await this.request(call, 'GET', path);
    if (error === 'credential') return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable or invalid') };
    if (error === 'request') return { retry: true, failure: failure(operation, 'TRANSPORT', 'Freshsales request failed') };
    if (status === 429) return { retry: true, retryAfterMs, failure: failure(operation, 'RATE_LIMIT', 'Freshsales rate limited the request') };
    if (status === 408 || status >= 500) return { retry: true, retryAfterMs, failure: failure(operation, 'AVAILABILITY', 'Freshsales is temporarily unavailable') };
    if (status === 404 && hasNotFound) return { branch: 'notFound', failure: failure(operation, 'NOT_FOUND', 'Freshsales did not find the resource') };
    if (status !== 200) return { branch: 'providerRejected', failure: failure(operation, 'PROVIDER_REJECTION', `Freshsales rejected HTTP ${status}`) };
    if (error === 'oversized') return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'Freshsales response exceeded the configured limit') };
    if (error) return { retry: true, failure: failure(operation, 'TRANSPORT', 'Freshsales response was interrupted') };
    return { body };
  }

  /** Resolve credentials and send one bounded provider request. */
  async request(call: Call, method: string, path: string, payload?: Record<string, unknown>,
    signal = call.context.cancellationSignal): Promise<FreshsalesResponse> {
    const empty = new Uint8Array();
    let apiKey: string;
    try {
      const resolved = await this.credentials.resolve(call, signal);
      apiKey = resolved.apiKey instanceof SecretString ? resolved.apiKey.reveal() : '';
    } catch { return { status: 0, body: empty, retryAfterMs: 0, error: 'credential' }; }
    if (!isHeaderSafeCredential(apiKey)) return { status: 0, body: empty, retryAfterMs: 0, error: 'credential' };

    try {
      const headers: Record<string, string> = {
        Accept: 'application/json', Authorization: `Token token=${apiKey}`, 'User-Agent': userAgent,
      };
      const body = payload === undefined ? undefined : Buffer.from(JSON.stringify(payload));
      if (body !== undefined) headers['Content-Type'] = 'application/json';
      const response = await this.sendRequest({
        url: `${this.baseUrl}${path}`, method, headers, body,
        maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
        addressPolicy: this.baseUrl.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
        signal,
      });
      const retryAfterMs = parseRetryAfter(headerValue(response.headers['retry-after']));
      if (response.body.length > this.maxResponseBytes)
        return { status: response.status, body: empty, retryAfterMs, error: 'oversized' };
      return { status: response.status, body: response.body, retryAfterMs };
    } catch (error) {
      if ((error instanceof BodyTooLargeError || error instanceof ProviderTransportError) && error.status !== undefined) {
        return { status: error.status, body: empty, retryAfterMs: parseRetryAfter(headerValue(error.headers?.['retry-after'])),
          error: error instanceof BodyTooLargeError ? 'oversized' : 'interrupted' };
      }
      return { status: 0, body: empty, retryAfterMs: 0, error: 'request' };
    }
  }

}

/** List Freshsales contact view IDs and names. */
export class ListContactViewsOperation implements Query<ListContactViewsInput, ContactViews> {
  /** Bind the provider client. */ constructor(private readonly client: FreshsalesClient) {}
  /** Return the manifest-generated operation definition. */ definition(): QueryDefinition { return ListContactViewsDefinition; }
  /** Read visible contact views. */
  async invoke(call: Call, _input: ListContactViewsInput): Promise<QueryAttempt<ContactViews>> {
    void _input;
    const result = await this.client.exchange(call, 'listContactViews', '/contacts/filters', false);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyViews(), {}, result.failure);
    const document = parseJSON(result.body!);
    if (!isObject(document) || !Array.isArray(document.filters)) return invalid('listContactViews', emptyViews());
    const views: ContactViewMetadata[] = [];
    for (const item of document.filters) {
      if (!isObject(item) || !isPositiveSafeInteger(item.id) || typeof item.name !== 'string' || !item.name) return invalid('listContactViews', emptyViews());
      views.push({ id: item.id, name: item.name });
    }
    return newQueryBranch('listed', { views });
  }
}

/** Read one Freshsales contact's identity without custom fields. */
export class GetContactOperation implements Query<GetContactInput, ContactMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: FreshsalesClient) {}
  /** Return the manifest-generated operation definition. */ definition(): QueryDefinition { return GetContactDefinition; }
  /** Validate the contact ID and read its metadata. */
  async invoke(call: Call, input: GetContactInput): Promise<QueryAttempt<ContactMetadata>> {
    if (!isValidContactID(input)) return terminal('getContact', 'defect', 'VALIDATION', 'contact ID must be a positive decimal identifier', emptyContact());
    const result = await this.client.exchange(call, 'getContact', `/contacts/${input.contactId}`, true);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyContact(), {}, result.failure);
    const document = parseJSON(result.body!);
    const contact = decodeContact(isObject(document) ? document.contact : undefined);
    if (!contact) return invalid('getContact', emptyContact());
    return newQueryBranch('found', contact);
  }
}

function isValidContactID(input: GetContactInput): boolean {
  return isValidDecimalID(input?.contactId);
}
export function isValidDecimalID(value: unknown): boolean {
  if (typeof value !== 'string' || value.length === 0 || /[^0-9]/.test(value)) return false;
  const significantDigits = value.replace(/^0+/, '');
  return significantDigits.length > 0 && significantDigits.length <= 19 && BigInt(significantDigits) <= 9223372036854775807n;
}
function decodeContact(value: unknown): ContactMetadata | undefined {
  if (!isObject(value) || !isPositiveSafeInteger(value.id)) return undefined;
  const firstName = optionalString(value.first_name);
  const lastName = optionalString(value.last_name);
  const emailAddress = optionalString(value.email);
  if (firstName === undefined || lastName === undefined || emailAddress === undefined) return undefined;
  return { id: value.id, firstName, lastName, emailAddress };
}
function optionalString(value: unknown): string | undefined { return value === undefined || value === null ? '' : typeof value === 'string' ? value : undefined; }
export function isPositiveSafeInteger(value: unknown): value is number { return typeof value === 'number' && Number.isSafeInteger(value) && value > 0; }
function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { provider: 'freshsales', operation, kind, message }; }
export function terminal<Output>(operation: string, branch: string, kind: Failure['kind'], message: string, empty: Output): QueryAttempt<Output> { return newQueryBranch(branch, empty, {}, failure(operation, kind, message)); }
export function invalid<Output>(operation: string, empty: Output): QueryAttempt<Output> { return terminal(operation, 'invalidResponse', 'PROTOCOL', 'Freshsales returned invalid JSON', empty); }
export function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
export function parseJSON(body: Uint8Array): unknown { try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; } }
function headerValue(value: string | string[] | undefined): string { return Array.isArray(value) ? value[0] ?? '' : value ?? ''; }
