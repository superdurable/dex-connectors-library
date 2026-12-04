// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { isIP } from 'node:net';
import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain,
  newQueryBranch, type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition, type ReceiptDraft,
} from '@superdurable/connectors-sdk';
import { newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { GetContactDefinition, SearchContactsDefinition, ListContactsDefinition, UpsertContactDefinition, DeleteContactDefinition, GetListDefinition, ListListsDefinition, UpdateListDefinition, DeleteListDefinition, CreateListDefinition, SendMailDefinition } from './generated/definitions.js';
import { parseJSONNumberTokens, decodeSignedInteger, type SignedInteger, type Contact, type ContactIDInput, type ContactJobOutput, type CreateListInput, type DeletedListOutput, type ListContactsInput, type ListIDInput, type ListListsInput, type ListListsOutput, type MarketingList, type SearchContactsInput, type SearchContactsOutput, type SendMailInput, type SendMailOutput, type UpdateListInput, type UpsertContactInput } from './generated/models.js';
import type { SendGridClient, Exchange } from './client.js';

const contactsPath = '/v3/marketing/contacts';
const listsPath = '/v3/marketing/lists';
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const dotAtom = /^(?:[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]|[\u0080-\u{10ffff}])+(?:\.(?:[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]|[\u0080-\u{10ffff}])+)*$/u;

interface Request {
  method: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE';
  path: string;
  parameters?: URLSearchParams;
  payload?: Record<string, unknown>;
}

class MarketingQuery<Input, Output> implements Query<Input, Output> {
  constructor(private readonly client: SendGridClient, private readonly contract: QueryDefinition,
    private readonly success: string, private readonly empty: () => Output,
    private readonly request: (input: Input) => Request,
    private readonly decode: (body: Uint8Array, input: Input) => Output, private readonly hasNotFound = false) {
    if (!client) throw new TypeError('SendGrid client is required');
  }

  /** Return the manifest Query contract. */
  definition(): QueryDefinition { return this.contract; }

  /** Validate the input and make one Marketing API request. */
  async invoke(call: Call, input: Input): Promise<QueryAttempt<Output>> {
    const operation = this.contract.operation.operationId;
    let request: Request;
    try { request = this.request(input); }
    catch { return newQueryBranch('defect', this.empty(), {}, failure(operation, 'VALIDATION')); }
    return this.client.query(call, operation, this.success, request.path, request.parameters ?? new URLSearchParams(),
      this.empty(), body => this.decode(body, input), { method: request.method, body: encode(request.payload), hasNotFound: this.hasNotFound });
  }
}

class MarketingMutation<Input, Output> implements Mutation<Input, Output> {
  constructor(private readonly client: SendGridClient, private readonly contract: MutationDefinition,
    private readonly success: string, private readonly accepted: number, private readonly empty: () => Output,
    private readonly request: (input: Input) => Request,
    private readonly decode: (body: Uint8Array, input: Input) => Output, private readonly hasNotFound = false) {
    if (!client) throw new TypeError('SendGrid client is required');
  }

  /** Return the manifest Mutation contract and retry policy. */
  definition(): MutationDefinition { return this.contract; }

  /** Return the stable Dex receipt identity. */
  idempotencyKey(callId: string): string { return callId; }

  /** Validate the mutation and classify a bounded provider attempt. */
  async invoke(call: Call, input: Input): Promise<MutationAttempt<Output>> {
    const operation = this.contract.operation.operationId;
    let request: Request;
    let body: Uint8Array | undefined;
    try {
      request = this.request(input);
      body = encode(request.payload);
    } catch { return branch(operation, 'defect', this.empty(), 'VALIDATION'); }
    if (operation === 'createList' || operation === 'sendMail') return this.limited(call, operation, request, body, input);
    const response = await this.client.request(call, request.method, request.path, request.parameters ?? new URLSearchParams(),
      body, call.context.cancellationSignal);
    const { status } = response;
    if (response.error === 'credential') return branch(operation, 'defect', this.empty(), 'AUTHENTICATION');
    if (status === 429) return retry(operation, operation === 'deleteContact' ? 'AVAILABILITY' : 'RATE_LIMIT', response.retryAfterMs);
    if (status >= 500 || response.error === 'request' || (status === 408 && operation !== 'deleteContact'))
      return retry(operation, 'AVAILABILITY', response.retryAfterMs);
    if (status !== this.accepted) {
      if (refused(status, response.body)) {
        if (status === 404 && this.hasNotFound) return branch(operation, 'notFound', this.empty(), 'NOT_FOUND');
        return branch(operation, 'providerRejected', this.empty(), 'PROVIDER_REJECTION');
      }
      return retry(operation, 'TRANSPORT');
    }
    if (response.error) {
      if (operation === 'deleteContact') return retry(operation, 'TRANSPORT');
      return retry(operation, response.error === 'tooLarge' ? 'RESPONSE_TOO_LARGE' : 'AVAILABILITY');
    }
    try { return newMutationBranch(this.success, this.decode(response.body, input), receipt(call)); }
    catch { return retry(operation, 'PROTOCOL'); }
  }

  private async limited(call: Call, operation: string, request: Request, body: Uint8Array | undefined, input: Input): Promise<MutationAttempt<Output>> {
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs!, { maxSends }); }
    catch { return branch(operation, 'defect', this.empty(), 'LOCAL_DEFECT'); }

    const decision = fence.decide();
    if (decision.kind === 'failClosed') return retry(operation, 'AVAILABILITY');
    const identity = decision.marker?.providerId;
    if (operation === 'createList' && identity) return this.confirmList(call, identity, input);
    if (decision.kind === 'readBackRequired') return uncertain(call, operation, this.empty());
    let response: Exchange;
    try {
      response = await fence.dispatch(signal => this.client.request(call, request.method, request.path, new URLSearchParams(), body, signal));
    } catch { return retry(operation, 'AVAILABILITY'); }
    const { status } = response;
    if (status === 429 || status === 503 || response.error === 'credential') {
      if (!await recordCanResend(fence)) return retry(operation, 'AVAILABILITY');
      return retry(operation, 'AVAILABILITY', response.retryAfterMs);
    }
    const prior = decision.priorSendUpperBound ?? 0;
    const atCap = prior + 1 >= maxSends;
    if (response.error || (status !== this.accepted && !refused(status, response.body))) {
      return atCap ? uncertain(call, operation, this.empty()) : retry(operation, 'TRANSPORT');
    }
    if (status !== this.accepted) {
      if (!await recordCanResend(fence)) return retry(operation, 'AVAILABILITY');
      if (!prior) return branch(operation, 'providerRejected', this.empty(), 'PROVIDER_REJECTION');
      return prior < maxSends ? retry(operation, 'TRANSPORT') : uncertain(call, operation, this.empty());
    }
    let result: Output;
    try { result = this.decode(response.body, input); }
    catch { return atCap ? uncertain(call, operation, this.empty()) : retry(operation, 'PROTOCOL'); }
    const providerId = operation === 'createList' ? resourceIdentity(result) : '';
    if (providerId) {
      try { await fence.recordProviderId(providerId); }
      catch { return retry(operation, 'AVAILABILITY'); }
    }
    return newMutationBranch(this.success, result, receipt(call, providerId));
  }

  private async confirmList(call: Call, identity: string, input: Input): Promise<MutationAttempt<Output>> {
    const response = await this.client.request(call, 'GET', listsPath + '/' + escapePath(identity), new URLSearchParams(),
      undefined, call.context.cancellationSignal);
    if (!response.error && response.status === 200) {
      try {
        const result = this.decode(response.body, input);
        if (resourceIdentity(result) === identity) return newMutationBranch(this.success, result, receipt(call, identity));
      } catch { /* The saved response could not be confirmed. */ }
    }
    return uncertain(call, 'createList', this.empty());
  }
}

function resourceIdentity(value: unknown): string {
  return text(object(value), 'id');
}

async function recordCanResend(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); } catch { return false; }
  return true;
}

function receipt(call: Call, providerObjectId?: string): ReceiptDraft {
  return { callId: call.id, provider: 'sendgrid',
    ...(call.idempotencyKey ? { idempotencyKey: call.idempotencyKey } : {}),
    ...(providerObjectId ? { providerObjectId } : {}) };
}

function failure(operation: string, kind: Failure['kind']): Failure {
  return { provider: 'sendgrid', operation, kind, message: 'SendGrid ' + kind.toLowerCase().replaceAll('_', ' ') };
}

function branch<Output>(operation: string, name: string, empty: Output, kind: Failure['kind']): MutationAttempt<Output> {
  return newMutationBranch(name, empty, {}, failure(operation, kind));
}

function retry<Output>(operation: string, kind: Failure['kind'], delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind), delay);
}

function uncertain<Output>(call: Call, operation: string, empty: Output): MutationAttempt<Output> {
  return newMutationUncertain(empty, failure(operation, 'TRANSPORT'), receipt(call));
}

function encode(payload: Record<string, unknown> | undefined): Uint8Array | undefined {
  return payload === undefined ? undefined : Buffer.from(JSON.stringify(payload));
}

function parse(body: Uint8Array): unknown { return parseJSONNumberTokens(Buffer.from(body).toString('utf8')); }

function object(value: unknown): Record<string, unknown> {
  if (typeof value !== 'object' || value === null || Array.isArray(value)) throw new Error('expected a provider object');
  return value as Record<string, unknown>;
}

function text(document: Record<string, unknown>, key: string): string {
  const value = document[key];
  if (value === undefined || value === null) return '';
  if (typeof value !== 'string') throw new Error('expected string');
  return value;
}

function count(document: Record<string, unknown>, key: string): SignedInteger {
  return decodeSignedInteger(document[key] ?? 0);
}

function required(value: string): string {
  if (!value) throw new Error('missing provider field');
  return value;
}

function id(value: string): string {
  if (!value || Buffer.byteLength(value) > 128 || /[/?#\r\n]/.test(value)) throw new Error('invalid resource ID');
  return value;
}

function escapePath(value: string): string {
  return encodeURIComponent(value)
    .replace(/[!'()*]/g, character => '%' + character.charCodeAt(0).toString(16).toUpperCase())
    .replace(/%24|%26|%2B|%3D|%3A|%40/g, code => String.fromCharCode(parseInt(code.slice(1), 16)));
}

function listName(value: string): string {
  if (!value.trim() || Buffer.byteLength(value) > 100) throw new Error('invalid list name');
  return value;
}

function contact(value: unknown): Contact {
  const data = object(value);
  const email = text(data, 'email'), firstName = text(data, 'first_name'), lastName = text(data, 'last_name');
  return { id: required(text(data, 'id')), ...(email ? { email } : {}),
    ...(firstName ? { firstName } : {}), ...(lastName ? { lastName } : {}) };
}

function contacts(body: Uint8Array, limit = 0): SearchContactsOutput {
  const data = object(parse(body));
  if (!Array.isArray(data.result)) throw new Error('missing contacts');
  const result = data.result.map(contact);
  return { contacts: limit ? result.slice(0, limit) : result, count: count(data, 'contact_count') };
}

function job(body: Uint8Array): ContactJobOutput { return { jobId: required(text(object(parse(body)), 'job_id')) }; }

function marketingList(value: unknown): MarketingList {
  const data = object(value);
  return { id: required(text(data, 'id')), name: required(text(data, 'name')), contactCount: count(data, 'contact_count') };
}

function createdList(body: Uint8Array, input: CreateListInput): MarketingList {
  const list = marketingList(parse(body));
  if (list.name !== input.name) throw new Error('created list name differs');
  return list;
}

function lists(body: Uint8Array): ListListsOutput {
  const data = object(parse(body));
  if (!Array.isArray(data.result)) throw new Error('missing lists');
  const metadata = object(data._metadata ?? {});
  const next = text(metadata, 'next');
  const total = count(metadata, 'count');
  const entries = data.result.map(marketingList);
  if (!next) return { lists: entries, count: total };
  if (!/^https?:/.test(next)) throw new Error('invalid next page URL');
  const nextPageToken = required(new URL(next).searchParams.get('page_token') ?? '');
  return { lists: entries, count: total, nextPageToken };
}

function refused(status: number, body: Uint8Array): boolean {
  if (!refusalStatuses.has(status)) return false;
  try {
    const errors = object(parse(body)).errors;
    if (!Array.isArray(errors)) return false;
    const messages = errors.filter(item => item !== null).map(item => text(object(item), 'message'));
    return messages.some(message => message.trim());
  } catch { return false; }
}

function address(value: string): string {
  const index = value.lastIndexOf('@');
  const local = value.slice(0, index);
  const domain = value.slice(index + 1);
  const literal = domain.startsWith('[') && domain.endsWith(']') && !domain.includes('%') && isIP(domain.slice(1, -1)) !== 0;
  if (index < 1 || Buffer.byteLength(value) > 254 || /[\r\n]/.test(value) || !dotAtom.test(local) || (!literal && !dotAtom.test(domain))) {
    throw new Error('invalid mail address');
  }
  return value;
}

function search(input: SearchContactsInput): Request {
  if (!input.query.trim() || Buffer.byteLength(input.query) > 4096) throw new Error('invalid contact query');
  return { method: 'POST', path: contactsPath + '/search', payload: { query: input.query } };
}

function listContacts(input: ListContactsInput): Request {
  const limit = input.limit ?? 0;
  if (!Number.isSafeInteger(limit) || limit < 0 || limit > 50) throw new Error('invalid contact limit');
  return { method: 'GET', path: contactsPath };
}

function listLists(input: ListListsInput): Request {
  const size = input.pageSize ?? 0;
  if (!Number.isSafeInteger(size) || size < 0 || size > 1000 || Buffer.byteLength(input.pageToken ?? '') > 2048) {
    throw new Error('invalid list pagination');
  }
  const parameters = new URLSearchParams({ page_size: String(size || 100) });
  if (input.pageToken) parameters.set('page_token', input.pageToken);
  return { method: 'GET', path: listsPath, parameters };
}

function upsert(input: UpsertContactInput): Request {
  if (Buffer.byteLength(input.firstName ?? '') > 50 || Buffer.byteLength(input.lastName ?? '') > 50) throw new Error('invalid contact name');
  return { method: 'PUT', path: contactsPath, payload: { contacts: [
    { email: address(input.email).toLowerCase(), ...(input.firstName ? { first_name: input.firstName } : {}),
      ...(input.lastName ? { last_name: input.lastName } : {}) },
  ] } };
}

function mail(input: SendMailInput): Request {
  const to = input.to ?? [], cc = input.cc ?? [], bcc = input.bcc ?? [];
  const text = input.text ?? '', html = input.html ?? '';
  if (!to.length || to.length + cc.length + bcc.length > 1000 || !input.subject.trim() ||
    Buffer.byteLength(input.subject) > 998 || !(text || html) || Buffer.byteLength(text) + Buffer.byteLength(html) > 1 << 20)
    throw new Error('invalid mail input');
  const emails = (values: string[]) => values.map(value => ({ email: address(value) }));
  return { method: 'POST', path: '/v3/mail/send', payload: {
    from: { email: address(input.from) }, subject: input.subject,
    personalizations: [{ to: emails(to), ...(cc.length ? { cc: emails(cc) } : {}), ...(bcc.length ? { bcc: emails(bcc) } : {}) }],
    content: [...(text ? [{ type: 'text/plain', value: text }] : []), ...(html ? [{ type: 'text/html', value: html }] : [])],
  } };
}

/** Read one marketing contact. */
export class GetContactOperation extends MarketingQuery<ContactIDInput, Contact> {
  /** Bind an authenticated provider client. */
  constructor(client: SendGridClient) {
    super(client, GetContactDefinition, 'found', () => ({ id: '' }),
      input => ({ method: 'GET', path: contactsPath + '/' + escapePath(id(input.id)) }), body => contact(parse(body)), true);
  }
}

/** Search marketing contacts with a bounded SGQL expression. */
export class SearchContactsOperation extends MarketingQuery<SearchContactsInput, SearchContactsOutput> {
  /** Bind an authenticated provider client. */
  constructor(client: SendGridClient) {
    super(client, SearchContactsDefinition, 'found', () => ({ contacts: [], count: 0 }),
      search, body => contacts(body));
  }
}

/** Read the recent contact sample. */
export class ListContactsOperation extends MarketingQuery<ListContactsInput, SearchContactsOutput> {
  /** Bind an authenticated provider client. */
  constructor(client: SendGridClient) {
    super(client, ListContactsDefinition, 'listed', () => ({ contacts: [], count: 0 }),
      listContacts, (body, input) => contacts(body, input.limit));
  }
}

/** Queue a contact upsert by email. */
export class UpsertContactOperation extends MarketingMutation<UpsertContactInput, ContactJobOutput> {
  /** Bind an authenticated provider client. */
  constructor(client: SendGridClient) {
    super(client, UpsertContactDefinition, 'queued', 202, () => ({ jobId: '' }),
      upsert, job);
  }
}

/** Queue deletion of one contact. */
export class DeleteContactOperation extends MarketingMutation<ContactIDInput, ContactJobOutput> {
  /** Bind an authenticated provider client. */
  constructor(client: SendGridClient) {
    super(client, DeleteContactDefinition, 'queued', 202, () => ({ jobId: '' }),
      input => ({ method: 'DELETE', path: contactsPath, parameters: new URLSearchParams({ ids: id(input.id) }) }), job);
  }
}

/** Read one static marketing list. */
export class GetListOperation extends MarketingQuery<ListIDInput, MarketingList> {
  /** Bind an authenticated provider client. */
  constructor(client: SendGridClient) {
    super(client, GetListDefinition, 'found', () => ({ id: '', name: '', contactCount: 0 }),
      input => ({ method: 'GET', path: listsPath + '/' + escapePath(id(input.id)) }), body => marketingList(parse(body)), true);
  }
}

/** Read one page of static marketing lists. */
export class ListListsOperation extends MarketingQuery<ListListsInput, ListListsOutput> {
  /** Bind an authenticated provider client. */
  constructor(client: SendGridClient) {
    super(client, ListListsDefinition, 'listed', () => ({ lists: [], count: 0 }),
      listLists, lists);
  }
}

/** Replace a static marketing list name. */
export class UpdateListOperation extends MarketingMutation<UpdateListInput, MarketingList> {
  /** Bind an authenticated provider client. */
  constructor(client: SendGridClient) {
    super(client, UpdateListDefinition, 'updated', 200, () => ({ id: '', name: '', contactCount: 0 }),
      input => ({ method: 'PATCH', path: listsPath + '/' + escapePath(id(input.id)), payload: { name: listName(input.name) } }), body => marketingList(parse(body)), true);
  }
}

/** Delete a list while retaining its contacts. */
export class DeleteListOperation extends MarketingMutation<ListIDInput, DeletedListOutput> {
  /** Bind an authenticated provider client. */
  constructor(client: SendGridClient) {
    super(client, DeleteListDefinition, 'deleted', 204, () => ({ id: '' }),
      input => ({ method: 'DELETE', path: listsPath + '/' + escapePath(id(input.id)) }), (_body, input) => ({ id: input.id }), true);
  }
}

/** Create a static marketing list. */
export class CreateListOperation extends MarketingMutation<CreateListInput, MarketingList> {
  /** Bind an authenticated provider client. */
  constructor(client: SendGridClient) {
    super(client, CreateListDefinition, 'created', 201, () => ({ id: '', name: '', contactCount: 0 }),
      input => ({ method: 'POST', path: listsPath, payload: { name: listName(input.name) } }), createdList);
  }
}

/** Submit one transactional email for delivery. */
export class SendMailOperation extends MarketingMutation<SendMailInput, SendMailOutput> {
  /** Bind an authenticated provider client. */
  constructor(client: SendGridClient) {
    super(client, SendMailDefinition, 'accepted', 202, () => ({ accepted: false }),
      mail, () => ({ accepted: true }));
  }
}
