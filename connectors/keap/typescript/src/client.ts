// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { GetContactDefinition } from './generated/definitions.js';
import type { Config, Credentials, ContactProfile, GetContactInput } from './generated/models.js';

import * as limited from './limited.js';
import * as mutations from './mutations.js';
import * as queries from './queries.js';

const emptyContact = (): ContactProfile => ({ id: '', givenName: '', familyName: '' });

/** Injectable provider sender for tests and local applications. */
export interface KeapClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'tooLarge' | 'interrupted';
}

/** Authenticated Keap CRM v2 client for contact lookups. */
export class KeapClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate provider configuration without contacting Keap. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: KeapClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Keap configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl ?? 'https://api.infusionsoft.com/crm').replace(/\/$/, '');
    this.timeoutMs = config.timeoutMs ?? 15_000;
    this.maxResponseBytes = config.maxResponseBytes ?? 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Keap request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the getContact Query. */ getContact(): GetContactOperation { return new GetContactOperation(this); }

  /** Bind the listContacts Query. */ listContacts(): queries.ListContactsOperation { return new queries.ListContactsOperation(this); }
  /** Bind the getCompany Query. */ getCompany(): queries.GetCompanyOperation { return new queries.GetCompanyOperation(this); }
  /** Bind the listCompanies Query. */ listCompanies(): queries.ListCompaniesOperation { return new queries.ListCompaniesOperation(this); }
  /** Bind the getContactNote Query. */ getContactNote(): queries.GetContactNoteOperation { return new queries.GetContactNoteOperation(this); }
  /** Bind the listContactNotes Query. */ listContactNotes(): queries.ListContactNotesOperation { return new queries.ListContactNotesOperation(this); }
  /** Bind the listContactTags Query. */ listContactTags(): queries.ListContactTagsOperation { return new queries.ListContactTagsOperation(this); }
  /** Bind the getOrder Query. */ getOrder(): queries.GetOrderOperation { return new queries.GetOrderOperation(this); }
  /** Bind the listOrders Query. */ listOrders(): queries.ListOrdersOperation { return new queries.ListOrdersOperation(this); }
  /** Bind the getProduct Query. */ getProduct(): queries.GetProductOperation { return new queries.GetProductOperation(this); }
  /** Bind the listProducts Query. */ listProducts(): queries.ListProductsOperation { return new queries.ListProductsOperation(this); }
  /** Bind the listEmails Query. */ listEmails(): queries.ListEmailsOperation { return new queries.ListEmailsOperation(this); }
  /** Bind the listFiles Query. */ listFiles(): queries.ListFilesOperation { return new queries.ListFilesOperation(this); }

  /** Bind the createCompany Mutation. */ createCompany(): limited.CreateCompanyOperation { return new limited.CreateCompanyOperation(this); }
  /** Bind the createContactNote Mutation. */ createContactNote(): limited.CreateContactNoteOperation { return new limited.CreateContactNoteOperation(this); }
  /** Bind the createOrder Mutation. */ createOrder(): limited.CreateOrderOperation { return new limited.CreateOrderOperation(this); }
  /** Bind the createProduct Mutation. */ createProduct(): limited.CreateProductOperation { return new limited.CreateProductOperation(this); }
  /** Bind the createEmailRecord Mutation. */ createEmailRecord(): limited.CreateEmailRecordOperation { return new limited.CreateEmailRecordOperation(this); }
  /** Bind the sendEmail Mutation. */ sendEmail(): limited.SendEmailOperation { return new limited.SendEmailOperation(this); }

  /** Bind the upsertContact Mutation. */ upsertContact(): mutations.UpsertContactOperation { return new mutations.UpsertContactOperation(this); }
  /** Bind the deleteContact Mutation. */ deleteContact(): mutations.DeleteContactOperation { return new mutations.DeleteContactOperation(this); }
  /** Bind the updateCompany Mutation. */ updateCompany(): mutations.UpdateCompanyOperation { return new mutations.UpdateCompanyOperation(this); }
  /** Bind the deleteCompany Mutation. */ deleteCompany(): mutations.DeleteCompanyOperation { return new mutations.DeleteCompanyOperation(this); }
  /** Bind the updateContactNote Mutation. */ updateContactNote(): mutations.UpdateContactNoteOperation { return new mutations.UpdateContactNoteOperation(this); }
  /** Bind the deleteContactNote Mutation. */ deleteContactNote(): mutations.DeleteContactNoteOperation { return new mutations.DeleteContactNoteOperation(this); }
  /** Bind the applyContactTag Mutation. */ applyContactTag(): mutations.ApplyContactTagOperation { return new mutations.ApplyContactTagOperation(this); }
  /** Bind the removeContactTag Mutation. */ removeContactTag(): mutations.RemoveContactTagOperation { return new mutations.RemoveContactTagOperation(this); }
  /** Bind the updateOrderTitle Mutation. */ updateOrderTitle(): mutations.UpdateOrderTitleOperation { return new mutations.UpdateOrderTitleOperation(this); }
  /** Bind the deleteOrder Mutation. */ deleteOrder(): mutations.DeleteOrderOperation { return new mutations.DeleteOrderOperation(this); }
  /** Bind the updateProduct Mutation. */ updateProduct(): mutations.UpdateProductOperation { return new mutations.UpdateProductOperation(this); }
  /** Bind the deleteProduct Mutation. */ deleteProduct(): mutations.DeleteProductOperation { return new mutations.DeleteProductOperation(this); }
  /** Bind the deleteEmailRecord Mutation. */ deleteEmailRecord(): mutations.DeleteEmailRecordOperation { return new mutations.DeleteEmailRecordOperation(this); }
  /** Bind the deleteFile Mutation. */ deleteFile(): mutations.DeleteFileOperation { return new mutations.DeleteFileOperation(this); }

  /** Resolve credentials and send one bounded contact lookup. */
  async get(call: Call, input: GetContactInput): Promise<Exchange> {
    return this.getPath(call, '/rest/v2/contacts/' + input.contactId + '?fields=id%2Cgiven_name%2Cfamily_name');
  }

  /** Resolve credentials and send one bounded Keap GET. */
  async getPath(call: Call, path: string): Promise<Exchange> {
    return this.request(call, 'GET', path);
  }

  /** Resolve credentials and send one bounded Keap REST call. */
  async request(call: Call, method: string, path: string, payload?: Record<string, unknown>,
    signal = call.context.cancellationSignal): Promise<Exchange> {
    let personalAccessToken: string;
    try {
      const credentials = await this.credentials.resolve(call, signal);
      personalAccessToken = credentials.personalAccessToken instanceof SecretString ? credentials.personalAccessToken.reveal() : '';
    } catch { return emptyExchange('credential'); }
    if (!isHeaderSafeCredential(personalAccessToken)) return emptyExchange('credential');
    const request: ProviderRequest = {
      url: this.baseURL + path, method,
      ...(payload === undefined ? {} : { body: Buffer.from(JSON.stringify(payload)) }),
      headers: { Accept: 'application/json', ...(payload === undefined ? {} : { 'Content-Type': 'application/json' }), Authorization: `Bearer ${personalAccessToken}` },
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal,
    };
    let response: ProviderResponse;
    let isTooLarge = false;
    try { response = await this.send(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        isTooLarge = true;
      } else if (error instanceof ProviderTransportError && error.status !== undefined) {
        return { status: error.status, body: new Uint8Array(), retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after')), error: 'interrupted' };
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (isTooLarge || response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Read one contact by ID from Keap CRM v2. */
export class GetContactOperation implements Query<GetContactInput, ContactProfile> {
  /** Bind the provider client. */ constructor(private readonly client: KeapClient) {}
  /** Return the generated Query definition. */ definition(): QueryDefinition { return GetContactDefinition; }
  /** Classify provider outcomes consistently with Go. */
  async invoke(call: Call, input: GetContactInput): Promise<QueryAttempt<ContactProfile>> {
    if (!isValidContactID(input?.contactId))
      return terminal('defect', 'VALIDATION', 'contactId must contain 1–128 ASCII letters, digits, hyphens, or underscores');
    const exchange = await this.client.get(call, input);
    if (exchange.error === 'credential') return terminal('defect', 'AUTHENTICATION', 'Keap credentials are unavailable or invalid');
    if (exchange.error === 'request') return retry('TRANSPORT', 'Keap request failed');
    if (exchange.status === 429) return retry('RATE_LIMIT', 'Keap rate limited the request', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return retry('AVAILABILITY', 'Keap is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status === 404) return terminal('notFound', 'NOT_FOUND', 'Keap did not find the contact');
    if (exchange.status !== 200) return terminal('providerRejected', 'PROVIDER_REJECTION', `Keap rejected HTTP ${exchange.status}`);
    if (exchange.error === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Keap response exceeded the configured limit');
    if (exchange.error) return retry('TRANSPORT', 'Keap response was interrupted');
    const contact = decodeContact(exchange.body, input.contactId);
    if (contact === undefined) return terminal('invalidResponse', 'PROTOCOL', 'Keap returned invalid contact JSON');
    return newQueryBranch('found', contact);
  }
}

export function isValidContactID(value: unknown): value is string { return typeof value === 'string' && value.length > 0 && value.length <= 128 && !/[^A-Za-z0-9_-]/.test(value); }
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange { return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error }; }
function failure(kind: Failure['kind'], message: string): Failure { return { provider: 'keap', operation: 'getContact', kind, message }; }
function terminal(branch: string, kind: Failure['kind'], message: string): QueryAttempt<ContactProfile> { return newQueryBranch(branch, emptyContact(), {}, failure(kind, message)); }
function retry(kind: Failure['kind'], message: string, delay = 0): QueryAttempt<ContactProfile> { return newQueryRetry(failure(kind, message), delay); }
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? entry[0] ?? '' : entry ?? '';
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function decodeContact(body: Uint8Array, contactID: string): ContactProfile | undefined {
  let raw: unknown;
  try { raw = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(body)) as unknown; } catch { return undefined; }
  if (!isObject(raw) || raw.id !== contactID) return undefined;
  const givenName = raw.given_name ?? '';
  const familyName = raw.family_name ?? '';
  if (typeof givenName !== 'string' || typeof familyName !== 'string') return undefined;
  return { id: contactID, givenName, familyName };
}
