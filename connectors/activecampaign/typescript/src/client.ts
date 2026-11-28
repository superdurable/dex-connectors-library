// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, newQueryBranch, newQueryRetry, type Call, type CredentialProvider, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { ListAccountsDefinition, GetAccountDefinition, ListTagsDefinition, GetTagDefinition, ListListsDefinition, GetListDefinition, ListDealNotesDefinition, GetDealNoteDefinition, ListAccountContactsDefinition, GetAccountContactDefinition, ListContactListMembershipsDefinition, ListContactTagsDefinition, ListConnectionsDefinition, GetConnectionDefinition, GetContactDefinition, ListContactsDefinition } from './generated/definitions.js';
import type { AccountMetadata, TagMetadata, ListMetadata, DealNoteMetadata, AccountsPage, TagsPage, ListsPage, DealNotesPage, ListAccountsInput, GetAccountInput, ListTagsInput, GetTagInput, ListListsInput, GetListInput, ListDealNotesInput, GetDealNoteInput, AccountContactAssociation, AccountContactsPage, ConnectionMetadata, ConnectionsPage, ContactListMembership, ContactListMembershipsPage, ContactTagAssociation, ContactTagAssociations, GetAccountContactInput, GetConnectionInput, ListAccountContactsInput, ListConnectionsInput, ListContactListMembershipsInput, ListContactTagsInput, Config, ContactMetadata, ContactsPage, Credentials, GetContactInput, ListContactsInput } from './generated/models.js';

const numericId = /^[0-9]{1,24}$/;
const countString = /^\+?[0-9]+$/;
const emptyContacts = (): ContactsPage => ({ contacts: [], offset: 0, limit: 0, total: 0 });
const emptyContact = (): ContactMetadata => ({ id: '', email: '', firstName: '', lastName: '' });

/** Optional transport dependency for provider tests and local Dex examples. */
export interface ActiveCampaignClientOptions {
  /** One bounded provider request sender. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
}

interface ProviderOutcome {
  body?: Uint8Array;
  branch?: string;
  failure?: Failure;
  retry?: boolean;
  retryAfterMs?: number;
}

/** Authenticated ActiveCampaign API client with call-time API Key resolution. */
export class ActiveCampaignClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate account configuration without contacting ActiveCampaign. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: ActiveCampaignClientOptions = {}) {
    if (!credentials) throw new TypeError('ActiveCampaign credential source is required');
    this.baseUrl = validateBaseURL(config.baseUrl);
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0) throw new TypeError('ActiveCampaign timeout is invalid');
    if (!Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0) throw new TypeError('ActiveCampaign response limit is invalid');
    this.sendRequest = options.send ?? sendProviderRequest;
  }

  /** Bind the contact page Query. */ listContacts(): ListContactsOperation { return new ListContactsOperation(this); }
  /** Bind the contact metadata Query. */ getContact(): GetContactOperation { return new GetContactOperation(this); }

  /** Bind the listAccounts Query. */
  listAccounts(): ListAccountsOperation { return new ListAccountsOperation(this); }

  /** Bind the getAccount Query. */
  getAccount(): GetAccountOperation { return new GetAccountOperation(this); }

  /** Bind the listTags Query. */
  listTags(): ListTagsOperation { return new ListTagsOperation(this); }

  /** Bind the getTag Query. */
  getTag(): GetTagOperation { return new GetTagOperation(this); }

  /** Bind the listLists Query. */
  listLists(): ListListsOperation { return new ListListsOperation(this); }

  /** Bind the getList Query. */
  getList(): GetListOperation { return new GetListOperation(this); }

  /** Bind the listDealNotes Query. */
  listDealNotes(): ListDealNotesOperation { return new ListDealNotesOperation(this); }

  /** Bind the getDealNote Query. */
  getDealNote(): GetDealNoteOperation { return new GetDealNoteOperation(this); }

  /** Bind the listAccountContacts Query. */
  listAccountContacts(): ListAccountContactsOperation { return new ListAccountContactsOperation(this); }
  /** Bind the getAccountContact Query. */
  getAccountContact(): GetAccountContactOperation { return new GetAccountContactOperation(this); }
  /** Bind the listContactListMemberships Query. */
  listContactListMemberships(): ListContactListMembershipsOperation { return new ListContactListMembershipsOperation(this); }
  /** Bind the listContactTags Query. */
  listContactTags(): ListContactTagsOperation { return new ListContactTagsOperation(this); }
  /** Bind the listConnections Query. */
  listConnections(): ListConnectionsOperation { return new ListConnectionsOperation(this); }
  /** Bind the getConnection Query. */
  getConnection(): GetConnectionOperation { return new GetConnectionOperation(this); }

  /** Send one read and classify transport, HTTP, and response-size outcomes. */
  async exchange(call: Call, operation: string, path: string, hasNotFound: boolean): Promise<ProviderOutcome> {
    let apiKey: string;
    try {
      const resolved = await this.credentials.resolve(call, call.context.cancellationSignal);
      apiKey = resolved.apiKey instanceof SecretString ? resolved.apiKey.reveal() : '';
    } catch { return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable or invalid') }; }
    if (!apiKey || !isHeaderSafeCredential(apiKey)) return { branch: 'defect', failure: failure(operation, 'AUTHENTICATION', 'connection credentials are unavailable or invalid') };
    const request: ProviderRequest = {
      url: `${this.baseUrl}${path}`, method: 'GET',
      headers: { Accept: 'application/json', 'Api-Token': apiKey },
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseUrl.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
    };
    let response: ProviderResponse;
    try { response = await this.sendRequest(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        if (response.status === 200) return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'ActiveCampaign response exceeded the configured limit') };
      } else return { retry: true, failure: failure(operation, 'TRANSPORT', 'ActiveCampaign request failed') };
    }
    const status = response.status;
    const retryAfter = headerValue(response.headers['retry-after']);
    if (status === 429) return { retry: true, retryAfterMs: parseRetryAfter(retryAfter), failure: failure(operation, 'RATE_LIMIT', 'ActiveCampaign rate limited the request') };
    if (status === 408 || status >= 500) return { retry: true, retryAfterMs: parseRetryAfter(retryAfter), failure: failure(operation, 'AVAILABILITY', 'ActiveCampaign is temporarily unavailable') };
    if (status === 404 && hasNotFound) return { branch: 'notFound', failure: failure(operation, 'NOT_FOUND', 'ActiveCampaign did not find the resource') };
    if (status !== 200) return { branch: 'providerRejected', failure: failure(operation, 'PROVIDER_REJECTION', `ActiveCampaign rejected HTTP ${status}`) };
    if (response.body.length > this.maxResponseBytes) return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', 'ActiveCampaign response exceeded the configured limit') };
    return { body: response.body };
  }
}

/** List one offset-based page of contacts accessible to the API user. */
export class ListContactsOperation implements Query<ListContactsInput, ContactsPage> {
  /** Bind the provider client. */ constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated operation definition. */ definition(): QueryDefinition { return ListContactsDefinition; }
  /** Validate pagination and read contact metadata. */
  async invoke(call: Call, input: ListContactsInput): Promise<QueryAttempt<ContactsPage>> {
    const offset = input.offset ?? 0;
    const limit = input.limit === undefined || input.limit === 0 ? 20 : input.limit;
    if (!isNonnegativeInteger(offset) || !isPositiveInteger(limit) || limit > 100) return terminal('listContacts', 'defect', 'VALIDATION', 'offset or limit is invalid', emptyContacts());
    const result = await this.client.exchange(call, 'listContacts', `/contacts?limit=${limit}&offset=${offset}`, false);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyContacts(), {}, result.failure);
    const document = parseJSON(result.body!);
    if (!isObject(document) || !Array.isArray(document.contacts) || !isObject(document.meta) || typeof document.meta.total !== 'string' || !countString.test(document.meta.total)) return invalid('listContacts', emptyContacts());
    const total = Number(document.meta.total);
    if (!Number.isSafeInteger(total) || total < 0) return invalid('listContacts', emptyContacts());
    const contacts: ContactMetadata[] = [];
    for (const item of document.contacts) {
      if (!isContact(item)) return invalid('listContacts', emptyContacts());
      contacts.push(contactMetadata(item));
    }
    return newQueryBranch('listed', { contacts, offset, limit, total });
  }
}

/** Read one contact without embedded relationship records. */
export class GetContactOperation implements Query<GetContactInput, ContactMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the generated operation definition. */ definition(): QueryDefinition { return GetContactDefinition; }
  /** Validate the contact ID and read its metadata. */
  async invoke(call: Call, input: GetContactInput): Promise<QueryAttempt<ContactMetadata>> {
    if (!isNumericId(input.contactId)) return terminal('getContact', 'defect', 'VALIDATION', 'contact ID must be numeric', emptyContact());
    const result = await this.client.exchange(call, 'getContact', `/contacts/${input.contactId}`, true);
    if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
    if (result.failure) return newQueryBranch(result.branch!, emptyContact(), {}, result.failure);
    const document = parseJSON(result.body!);
    if (!isObject(document) || !isContact(document.contact)) return invalid('getContact', emptyContact());
    return newQueryBranch('found', contactMetadata(document.contact));
  }
}

function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { provider: 'activecampaign', operation, kind, message }; }
function terminal<Output>(operation: string, branch: string, kind: Failure['kind'], message: string, empty: Output): QueryAttempt<Output> { return newQueryBranch(branch, empty, {}, failure(operation, kind, message)); }
function invalid<Output>(operation: string, empty: Output): QueryAttempt<Output> { return terminal(operation, 'invalidResponse', 'PROTOCOL', 'ActiveCampaign returned invalid JSON', empty); }
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function isNumericId(value: unknown): value is string { return typeof value === 'string' && numericId.test(value); }
function isPositiveInteger(value: unknown): value is number { return typeof value === 'number' && Number.isSafeInteger(value) && value > 0; }
function isNonnegativeInteger(value: unknown): value is number { return typeof value === 'number' && Number.isSafeInteger(value) && value >= 0; }
function isContact(value: unknown): value is Record<string, string> { return isObject(value) && isNumericId(value.id) && ['email', 'firstName', 'lastName'].every(field => value[field] === undefined || typeof value[field] === 'string'); }
function contactMetadata(value: Record<string, string>): ContactMetadata { return { id: value.id ?? '', email: value.email ?? '', firstName: value.firstName ?? '', lastName: value.lastName ?? '' }; }
function parseJSON(body: Uint8Array): unknown { try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; } }
function headerValue(value: string | string[] | undefined): string { return Array.isArray(value) ? value[0] ?? '' : value ?? ''; }

function record(value: unknown): Record<string, unknown> {
  if (!isObject(value)) throw new TypeError('expected a provider object');
  return Object.fromEntries(Object.entries(value).map(([key, item]) => [key.toLowerCase(), item]));
}

function text(value: Record<string, unknown>, key: string): string {
  const field = value[key.toLowerCase()] ?? '';
  if (typeof field !== 'string') throw new TypeError('expected a provider string');
  return field;
}

function required(value: Record<string, unknown>, key: string): string {
  const field = text(value, key);
  if (!field) throw new TypeError('missing metadata field');
  return field;
}

function identifier(value: Record<string, unknown>, key = 'id'): string {
  const field = text(value, key);
  if (!isNumericId(field)) throw new TypeError('invalid metadata ID');
  return field;
}

function count(value: string): number {
  if (!/^[+-]?[0-9]+$/.test(value)) throw new TypeError('invalid count');
  const parsed = Number(value);
  if (!isNonnegativeInteger(parsed)) throw new TypeError('count out of range');
  return parsed || 0;
}

function account(value: Record<string, unknown>): AccountMetadata {
  return { id: identifier(value), name: required(value, 'name'), accountUrl: text(value, 'accountUrl') };
}

function tag(value: Record<string, unknown>): TagMetadata {
  const tagType = text(value, 'tagType');
  if (tagType !== 'contact') throw new TypeError('expected a contact tag');
  return {
    id: identifier(value),
    name: required(value, 'tag'),
    description: text(value, 'description'),
    tagType,
  };
}

function mailingList(value: Record<string, unknown>, includeCounts: boolean): ListMetadata {
  const active = text(value, 'active_subscribers');
  const nonDeleted = text(value, 'non_deleted_subscribers');
  return {
    id: identifier(value),
    name: required(value, 'name'),
    activeSubscribers: includeCounts ? count(active || '0') : 0,
    nonDeletedSubscribers: includeCounts ? count(nonDeleted || '0') : 0,
  };
}

function dealNote(value: Record<string, unknown>, owner?: string): DealNoteMetadata {
  const dealId = identifier(value, 'relid');
  if (text(value, 'reltype') !== 'Deal' || (owner !== undefined && owner !== dealId))
    throw new TypeError('note belongs to a different resource');
  return { id: identifier(value), dealId, text: required(value, 'note') };
}

async function getMetadata<Output>(
  client: ActiveCampaignClient,
  call: Call,
  operation: string,
  collection: string,
  id: string,
  field: string,
  project: (row: Record<string, unknown>) => Output,
  empty: Output,
): Promise<QueryAttempt<Output>> {
  if (!isNumericId(id)) return terminal(operation, 'defect', 'VALIDATION', 'invalid resource ID', empty);
  const reply = await client.exchange(call, operation, `/${collection}/${id}`, true);
  if (reply.retry) return newQueryRetry(reply.failure!, reply.retryAfterMs);
  if (reply.failure) return newQueryBranch(reply.branch!, empty, {}, reply.failure);
  try {
    return newQueryBranch('found', project(record(record(parseJSON(reply.body!))[field.toLowerCase()])));
  } catch {
    return invalid(operation, empty);
  }
}

async function listMetadata<Item, Page>(
  client: ActiveCampaignClient,
  call: Call,
  operation: string,
  collection: string,
  input: { offset?: number; limit?: number },
  project: (row: Record<string, unknown>) => Item,
  page: (items: Item[], offset: number, limit: number, total: number) => Page,
  options: {
    filters?: Record<string, string>;
    providerPagination?: boolean;
    emptyPage?: Page;
    decode?: (body: Uint8Array) => unknown;
  } = {},
): Promise<QueryAttempt<Page>> {
  const offset = input.offset ?? 0;
  const limit = input.limit === undefined || input.limit === 0 ? 20 : input.limit;
  const empty = options.emptyPage ?? page([], 0, 0, 0);
  if (!isNonnegativeInteger(offset) || !isPositiveInteger(limit) || limit > 100)
    return terminal(operation, 'defect', 'VALIDATION', 'invalid page selection', empty);
  const parameters = new URLSearchParams(options.filters);
  if (!options.providerPagination || input.limit) parameters.set('limit', String(limit));
  if (!options.providerPagination || offset) parameters.set('offset', String(offset));
  parameters.sort();
  const query = parameters.toString().replace(/\*/g, '%2A').replace(/%7E/g, '~');
  const reply = await client.exchange(call, operation, '/' + collection + (query ? '?' + query : ''), false);
  if (reply.retry) return newQueryRetry(reply.failure!, reply.retryAfterMs);
  if (reply.failure) return newQueryBranch(reply.branch!, empty, {}, reply.failure);
  try {
    const envelope = record((options.decode ?? parseJSON)(reply.body!));
    const rows = envelope[collection.toLowerCase()];
    if (!Array.isArray(rows)) return invalid(operation, empty);
    return newQueryBranch(
      'listed',
      page(
        rows.map((row) => project(record(row))),
        offset,
        limit,
        count(text(record(envelope.meta), 'total')),
      ),
    );
  } catch {
    return invalid(operation, empty);
  }
}

/** Read one page of accounts through the ActiveCampaign API. */
export class ListAccountsOperation implements Query<ListAccountsInput, AccountsPage> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest contract for listAccounts. */
  definition(): QueryDefinition {
    return ListAccountsDefinition;
  }
  /** Validate the selection and return public metadata or a classified failure. */
  async invoke(call: Call, input: ListAccountsInput): Promise<QueryAttempt<AccountsPage>> {
    return listMetadata(
      this.client,
      call,
      'listAccounts',
      'accounts',
      input,
      account,
      (accounts, offset, limit, total) => ({ accounts, offset, limit, total }),
    );
  }
}

/** Read one account through the ActiveCampaign API. */
export class GetAccountOperation implements Query<GetAccountInput, AccountMetadata> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest contract for getAccount. */
  definition(): QueryDefinition {
    return GetAccountDefinition;
  }
  /** Validate the selection and return public metadata or a classified failure. */
  async invoke(call: Call, input: GetAccountInput): Promise<QueryAttempt<AccountMetadata>> {
    return getMetadata(this.client, call, 'getAccount', 'accounts', input.accountId, 'account', account, {
      id: '',
      name: '',
      accountUrl: '',
    });
  }
}

/** Read one page of tags through the ActiveCampaign API. */
export class ListTagsOperation implements Query<ListTagsInput, TagsPage> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest contract for listTags. */
  definition(): QueryDefinition {
    return ListTagsDefinition;
  }
  /** Validate the selection and return public metadata or a classified failure. */
  async invoke(call: Call, input: ListTagsInput): Promise<QueryAttempt<TagsPage>> {
    return listMetadata(this.client, call, 'listTags', 'tags', input, tag, (tags, offset, limit, total) => ({
      tags,
      offset,
      limit,
      total,
    }));
  }
}

/** Read one tag through the ActiveCampaign API. */
export class GetTagOperation implements Query<GetTagInput, TagMetadata> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest contract for getTag. */
  definition(): QueryDefinition {
    return GetTagDefinition;
  }
  /** Validate the selection and return public metadata or a classified failure. */
  async invoke(call: Call, input: GetTagInput): Promise<QueryAttempt<TagMetadata>> {
    return getMetadata(this.client, call, 'getTag', 'tags', input.tagId, 'tag', tag, {
      id: '',
      name: '',
      description: '',
      tagType: '',
    });
  }
}

/** Read one page of lists through the ActiveCampaign API. */
export class ListListsOperation implements Query<ListListsInput, ListsPage> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest contract for listLists. */
  definition(): QueryDefinition {
    return ListListsDefinition;
  }
  /** Validate the selection and return public metadata or a classified failure. */
  async invoke(call: Call, input: ListListsInput): Promise<QueryAttempt<ListsPage>> {
    return listMetadata(
      this.client,
      call,
      'listLists',
      'lists',
      input,
      (row) => mailingList(row, true),
      (lists, offset, limit, total) => ({ lists, offset, limit, total }),
    );
  }
}

/** Read one list through the ActiveCampaign API. */
export class GetListOperation implements Query<GetListInput, ListMetadata> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest contract for getList. */
  definition(): QueryDefinition {
    return GetListDefinition;
  }
  /** Validate the selection and return public metadata or a classified failure. */
  async invoke(call: Call, input: GetListInput): Promise<QueryAttempt<ListMetadata>> {
    return getMetadata(
      this.client,
      call,
      'getList',
      'lists',
      input.listId,
      'list',
      (row) => mailingList(row, false),
      { id: '', name: '', activeSubscribers: 0, nonDeletedSubscribers: 0 },
    );
  }
}

/** Read one page of notes through the ActiveCampaign API. */
export class ListDealNotesOperation implements Query<ListDealNotesInput, DealNotesPage> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest contract for listDealNotes. */
  definition(): QueryDefinition {
    return ListDealNotesDefinition;
  }
  /** Validate the selection and return public metadata or a classified failure. */
  async invoke(call: Call, input: ListDealNotesInput): Promise<QueryAttempt<DealNotesPage>> {
    if (!isNumericId(input.dealId))
      return terminal('listDealNotes', 'defect', 'VALIDATION', 'invalid deal ID', {
        notes: [],
        offset: 0,
        limit: 0,
        total: 0,
      });
    return listMetadata(
      this.client,
      call,
      'listDealNotes',
      'notes',
      input,
      (row) => dealNote(row, input.dealId),
      (notes, offset, limit, total) => ({ notes, offset, limit, total }),
      { filters: { 'filters[relid]': input.dealId, 'filters[reltype]': 'Deal' } },
    );
  }
}

/** Read one note through the ActiveCampaign API. */
export class GetDealNoteOperation implements Query<GetDealNoteInput, DealNoteMetadata> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest contract for getDealNote. */
  definition(): QueryDefinition {
    return GetDealNoteDefinition;
  }
  /** Validate the selection and return public metadata or a classified failure. */
  async invoke(call: Call, input: GetDealNoteInput): Promise<QueryAttempt<DealNoteMetadata>> {
    return getMetadata(this.client, call, 'getDealNote', 'notes', input.noteId, 'note', dealNote, {
      id: '',
      dealId: '',
      text: '',
    });
  }
}

function accountContact(row: Record<string, unknown>): AccountContactAssociation {
  return {
    id: identifier(row),
    accountId: identifier(row, 'account'),
    contactId: identifier(row, 'contact'),
    jobTitle: text(row, 'jobTitle'),
  };
}

function commerceConnection(row: Record<string, unknown>): ConnectionMetadata {
  return {
    id: identifier(row),
    service: required(row, 'service'),
    externalId: required(row, 'externalid'),
    name: required(row, 'name'),
    listId: text(row, 'listId'),
  };
}

function validConnectionFilter(value: string): boolean {
  return typeof value === 'string' && Buffer.byteLength(value, 'utf8') <= 250 && !/[\r\n]/.test(value);
}

function parseMemberships(body: Uint8Array): unknown {
  // Go checks the status token before coercion, distinguishing 1 from 1.0 and 1e0.
  return JSON.parse(
    Buffer.from(body).toString('utf8'),
    (key: string, value: unknown, context?: { source?: string }) => {
      if (
        key.toLowerCase() === 'status' &&
        typeof value === 'number' &&
        !/^-?[0-9]+$/.test(context?.source ?? '')
      )
        return null;
      return value;
    },
  ) as unknown;
}

function contactMembership(row: Record<string, unknown>, owner: string): ContactListMembership {
  const status = typeof row.status === 'string' ? count(row.status) : row.status;
  if (!isNonnegativeInteger(status) || status > 3 || identifier(row, 'contact') !== owner)
    throw new TypeError('invalid contact membership');
  return { id: identifier(row), contactId: owner, listId: identifier(row, 'list'), status };
}

function contactTag(row: Record<string, unknown>, owner: string): ContactTagAssociation {
  if (identifier(row, 'contact') !== owner) throw new TypeError('tag belongs to a different contact');
  return { associationId: identifier(row), contactId: owner, tagId: identifier(row, 'tag') };
}

/** Run the listAccountContacts Query through the bound ActiveCampaign client. */
export class ListAccountContactsOperation implements Query<ListAccountContactsInput, AccountContactsPage> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query definition. */
  definition(): QueryDefinition {
    return ListAccountContactsDefinition;
  }
  /** Validate the selection and return public metadata or a classified provider outcome. */
  async invoke(call: Call, input: ListAccountContactsInput): Promise<QueryAttempt<AccountContactsPage>> {
    const empty = { associations: [], offset: 0, limit: 0, total: 0 };
    const filters: Record<string, string> = {};
    for (const [key, value] of [
      ['filters[account]', input.accountId],
      ['filters[contact]', input.contactId],
    ] as const) {
      if (value !== undefined && value !== '') {
        if (!isNumericId(value))
          return terminal(
            'listAccountContacts',
            'defect',
            'VALIDATION',
            'invalid account or contact ID',
            empty,
          );
        filters[key] = value;
      }
    }
    return listMetadata(
      this.client,
      call,
      'listAccountContacts',
      'accountContacts',
      input,
      accountContact,
      (associations, offset, limit, total) => ({ associations, offset, limit, total }),
      { filters },
    );
  }
}

/** Run the getAccountContact Query through the bound ActiveCampaign client. */
export class GetAccountContactOperation implements Query<GetAccountContactInput, AccountContactAssociation> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query definition. */
  definition(): QueryDefinition {
    return GetAccountContactDefinition;
  }
  /** Validate the selection and return public metadata or a classified provider outcome. */
  async invoke(call: Call, input: GetAccountContactInput): Promise<QueryAttempt<AccountContactAssociation>> {
    return getMetadata(
      this.client,
      call,
      'getAccountContact',
      'accountContacts',
      input.associationId,
      'accountContact',
      accountContact,
      { id: '', accountId: '', contactId: '', jobTitle: '' },
    );
  }
}

/** Run the listContactListMemberships Query through the bound ActiveCampaign client. */
export class ListContactListMembershipsOperation implements Query<
  ListContactListMembershipsInput,
  ContactListMembershipsPage
> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query definition. */
  definition(): QueryDefinition {
    return ListContactListMembershipsDefinition;
  }
  /** Validate the selection and return public metadata or a classified provider outcome. */
  async invoke(
    call: Call,
    input: ListContactListMembershipsInput,
  ): Promise<QueryAttempt<ContactListMembershipsPage>> {
    const emptyPage = { memberships: [], contactId: '', offset: 0, limit: 0, total: 0 };
    if (!isNumericId(input.contactId))
      return terminal('listContactListMemberships', 'defect', 'VALIDATION', 'invalid contact ID', emptyPage);
    return listMetadata(
      this.client,
      call,
      'listContactListMemberships',
      'contactLists',
      input,
      (row) => contactMembership(row, input.contactId),
      (memberships, offset, limit, total) => ({
        memberships,
        contactId: input.contactId,
        offset,
        limit,
        total,
      }),
      { filters: { contact: input.contactId }, emptyPage, decode: parseMemberships },
    );
  }
}

/** Run the listContactTags Query through the bound ActiveCampaign client. */
export class ListContactTagsOperation implements Query<ListContactTagsInput, ContactTagAssociations> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query definition. */
  definition(): QueryDefinition {
    return ListContactTagsDefinition;
  }
  /** Validate the selection and return public metadata or a classified provider outcome. */
  async invoke(call: Call, input: ListContactTagsInput): Promise<QueryAttempt<ContactTagAssociations>> {
    const empty = { contactId: '', tags: [] };
    if (!isNumericId(input.contactId))
      return terminal('listContactTags', 'defect', 'VALIDATION', 'invalid contact ID', empty);
    const reply = await this.client.exchange(
      call,
      'listContactTags',
      `/contacts/${input.contactId}/contactTags`,
      true,
    );
    if (reply.retry) return newQueryRetry(reply.failure!, reply.retryAfterMs);
    if (reply.failure) return newQueryBranch(reply.branch!, empty, {}, reply.failure);
    try {
      const entries = record(parseJSON(reply.body!)).contacttags;
      if (!Array.isArray(entries)) return invalid('listContactTags', empty);
      return newQueryBranch('listed', {
        contactId: input.contactId,
        tags: entries.map((row) => contactTag(record(row), input.contactId)),
      });
    } catch {
      return invalid('listContactTags', empty);
    }
  }
}

/** Run the listConnections Query through the bound ActiveCampaign client. */
export class ListConnectionsOperation implements Query<ListConnectionsInput, ConnectionsPage> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query definition. */
  definition(): QueryDefinition {
    return ListConnectionsDefinition;
  }
  /** Validate the selection and return public metadata or a classified provider outcome. */
  async invoke(call: Call, input: ListConnectionsInput): Promise<QueryAttempt<ConnectionsPage>> {
    const service = input.service ?? '',
      externalId = input.externalId ?? '';
    if (!validConnectionFilter(service) || !validConnectionFilter(externalId))
      return terminal('listConnections', 'defect', 'VALIDATION', 'invalid service or external ID', {
        connections: [],
        total: 0,
      });
    const filters: Record<string, string> = {};
    if (service) filters['filters[service]'] = service;
    if (externalId) filters['filters[externalid]'] = externalId;
    return listMetadata(
      this.client,
      call,
      'listConnections',
      'connections',
      input,
      commerceConnection,
      (connections, _offset, _limit, total) => ({ connections, total }),
      { filters, providerPagination: true },
    );
  }
}

/** Run the getConnection Query through the bound ActiveCampaign client. */
export class GetConnectionOperation implements Query<GetConnectionInput, ConnectionMetadata> {
  /** Bind the provider client. */
  constructor(private readonly client: ActiveCampaignClient) {}
  /** Return the manifest-generated Query definition. */
  definition(): QueryDefinition {
    return GetConnectionDefinition;
  }
  /** Validate the selection and return public metadata or a classified provider outcome. */
  async invoke(call: Call, input: GetConnectionInput): Promise<QueryAttempt<ConnectionMetadata>> {
    return getMetadata(
      this.client,
      call,
      'getConnection',
      'connections',
      input.connectionId,
      'connection',
      commerceConnection,
      { id: '', service: '', externalId: '', name: '', listId: '' },
    );
  }
}
