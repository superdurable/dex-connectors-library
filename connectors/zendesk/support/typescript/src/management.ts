// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch,
  newQueryRetry, zeroReceipt, type Call, type Failure, type Mutation, type MutationAttempt,
  type MutationDefinition, type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { integerText, isBareEmailAddress, isPositiveInteger, zendeskFailure, type ZendeskClient,
  type ZendeskExchange, type ZendeskResponse } from './client.js';
import * as definitions from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens, type SignedInteger } from './generated/models.js';
import type * as models from './generated/models.js';
import { decodeTicketWire, isDefiniteRefusal } from './operations.js';

type Document = Record<string, unknown>;
type Resource = { id: SignedInteger };
type QueryParameters = Record<string, string>;
const emptyResponse: ZendeskResponse = { status: 0, requestId: '', headers: {}, body: new Uint8Array() };
const checkpointFailure = 'Zendesk dispatch checkpoint is unavailable';

abstract class Operation<Output> {
  protected abstract readonly operation: string;
  protected abstract readonly empty: Output;

  /** Bind the Zendesk client. */
  constructor(protected readonly client: ZendeskClient) {
    if (!client) throw new Error('Zendesk client is required');
  }
}

abstract class ZendeskQuery<Input, Output> extends Operation<Output> implements Query<Input, Output> {
  protected abstract readonly contract: QueryDefinition;

  /** Return the generated Query definition. */
  definition(): QueryDefinition { return this.contract; }

  /** Execute one Query inside a Dex Step. */
  abstract invoke(call: Call, input: Input): Promise<QueryAttempt<Output>>;

  protected defect(): QueryAttempt<Output> {
    return newQueryBranch('defect', this.empty, zeroReceipt(),
      zendeskFailure(this.operation, 'VALIDATION', 'Zendesk query input is invalid'));
  }

  protected async read(call: Call, path: string, branch: string, decode: (document: Document) => Output,
    query?: QueryParameters, hasNotFound = false): Promise<QueryAttempt<Output>> {
    const resolved = await this.client.resolveWriteCredentials(call, this.operation);
    if (resolved.kind !== 'resolved') return newQueryBranch('defect', this.empty, zeroReceipt(), resolved.failure);
    const result = await this.client.exchange(call, resolved.credentials, this.operation, 'GET', path, query);
    const receipt = this.client.receipt(call, result.response);
    if (result.outcome === 'retry') return newQueryRetry(result.failure, result.retryAfterMs);
    if (result.outcome !== 'success') {
      const failureBranch = result.outcome === 'defect' ? 'defect'
        : result.outcome === 'invalid' ? 'invalidResponse'
        : result.outcome === 'notFound' && hasNotFound ? 'notFound' : 'providerRejected';
      return newQueryBranch(failureBranch, this.empty, receipt, result.failure);
    }
    try { return newQueryBranch(branch, decode(documentJSON(result.response.body)), receipt); }
    catch {
      return newQueryBranch('invalidResponse', this.empty, receipt,
        zendeskFailure(this.operation, 'PROTOCOL', 'Zendesk returned invalid resource data'));
    }
  }
}

abstract class ZendeskMutation<Input, Output> extends Operation<Output> implements Mutation<Input, Output> {
  protected abstract readonly contract: MutationDefinition;

  /** Return the generated Mutation definition. */
  definition(): MutationDefinition { return this.contract; }

  /** Correlate retries without setting a provider idempotency header. */
  idempotencyKey(callId: string, input: Input): string {
    void input;
    return callId;
  }

  /** Execute one Mutation inside a Dex Step. */
  abstract invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;

  protected defect(): MutationAttempt<Output> {
    return newMutationBranch('defect', this.empty, zeroReceipt(),
      zendeskFailure(this.operation, 'VALIDATION', 'Zendesk write input is invalid'));
  }

  protected retry(kind: Failure['kind'], message: string, delay?: number): MutationAttempt<Output> {
    return newMutationRetry(zendeskFailure(this.operation, kind, message), delay);
  }

  protected async write(call: Call, method: 'PUT' | 'DELETE', path: string, identity: SignedInteger,
    branch: string, decode: (response: ZendeskResponse) => Output, payload?: Document): Promise<MutationAttempt<Output>> {
    const resolved = await this.client.resolveWriteCredentials(call, this.operation);
    if (resolved.kind !== 'resolved') return newMutationBranch('defect', this.empty, zeroReceipt(), resolved.failure);
    const result = await this.client.exchange(call, resolved.credentials, this.operation, method, path, undefined, payload);
    const receipt = this.client.receipt(call, result.response, identity);
    if (result.outcome === 'success') {
      try { return newMutationBranch(branch, decode(result.response), receipt); }
      catch { return this.retry('PROTOCOL', 'Zendesk write response is invalid'); }
    }
    if (result.outcome === 'retry') return newMutationRetry(result.failure, result.retryAfterMs);
    if (result.outcome === 'defect') return newMutationBranch('defect', this.empty, receipt, result.failure);
    if (!definiteNewRefusal(result)) {
      return this.retry('AVAILABILITY', 'Zendesk write outcome is unconfirmed', result.retryAfterMs);
    }
    return newMutationBranch(result.outcome === 'notFound' ? 'notFound' : 'providerRejected', this.empty, receipt, result.failure);
  }
}

interface ExternalReadback<Entity> {
  path: string;
  query: QueryParameters;
  decode: (body: Uint8Array) => Iterable<Entity>;
  matchesExternalId: (entity: Entity) => boolean;
}

interface Creation<Entity, Output> {
  method: 'POST' | 'PUT';
  path: string;
  status: number;
  branch: string;
  idPath: (id: string) => string;
  decode: (body: Uint8Array) => Entity;
  convert: (entity: Entity) => Output;
  matches: (entity: Entity) => boolean;
  payload?: Document;
  external?: ExternalReadback<Entity> | undefined;
  hasNotFound?: boolean;
}

abstract class ZendeskLimitedWrite<Input, Output> extends ZendeskMutation<Input, Output> {
  protected async create<Entity extends Resource>(call: Call, request: Creation<Entity, Output>): Promise<MutationAttempt<Output>> {
    let fence: Fence;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends: definitionMaxSends(this.contract) }); }
    catch {
      return newMutationBranch('defect', this.empty, zeroReceipt(), zendeskFailure(this.operation, 'LOCAL_DEFECT', checkpointFailure));
    }
    const decision = await fence.decide();
    const prior = decision.priorSendUpperBound ?? 0;
    const resolved = await this.client.resolveWriteCredentials(call, this.operation);
    if (resolved.kind !== 'resolved') {
      if (decision.kind === 'sendAllowed' && prior === 0) {
        try { await fence.recordNotSent(); } catch { /* The credential failure prevented the write from starting. */ }
      }
      if (prior && decision.kind === 'readBackRequired' && resolved.kind === 'terminal') {
        return newMutationUncertain(this.empty, resolved.failure, this.client.receipt(call, emptyResponse));
      }
      if (prior || resolved.kind === 'transient') return newMutationRetry(resolved.failure);
      return newMutationBranch('defect', this.empty, zeroReceipt(), resolved.failure);
    }
    const credentials = resolved.credentials;
    const marker = decision.marker;
    if (marker?.providerId && marker.callId === call.id) {
      const read = await this.client.exchange(call, credentials, this.operation, 'GET', request.idPath(marker.providerId));
      const entity = matchingResource(read, request);
      if (entity) return this.created(call, read, request, entity);
      return this.retry('AVAILABILITY', 'Zendesk ID read-back is unavailable');
    }
    if (prior && request.external) {
      const lookup = request.external;
      const read = await this.client.exchange(call, credentials, this.operation, 'GET', lookup.path, lookup.query);
      if (read.outcome !== 'success') {
        return this.retry('AVAILABILITY', 'Zendesk external ID read-back is unavailable', read.retryAfterMs);
      }
      try {
        for (const entity of lookup.decode(read.response.body)) {
          if (request.matches(entity)) return this.created(call, read, request, entity);
          if (lookup.matchesExternalId(entity)) return this.retry('CONFLICT', 'Zendesk external ID belongs to an unconfirmed resource');
        }
      } catch { return this.retry('AVAILABILITY', 'Zendesk external ID read-back is invalid'); }
    }
    if (decision.kind === 'failClosed') return this.retry('AVAILABILITY', checkpointFailure);
    if (decision.kind !== 'sendAllowed' && decision.kind !== 'readBackThenResendAllowed') {
      return newMutationUncertain(this.empty,
        zendeskFailure(this.operation, 'TRANSPORT', 'An earlier Zendesk write may have succeeded'),
        this.client.receipt(call, emptyResponse));
    }
    let sent: ZendeskExchange;
    try {
      sent = await fence.dispatch(signal => this.client.exchange(call, credentials, this.operation, request.method,
        request.path, undefined, request.payload, undefined, { signal }));
    } catch { return this.retry('AVAILABILITY', checkpointFailure); }
    if (sent.outcome !== 'success' && (sent.response.status === 429 || sent.response.status === 503)) {
      try { await fence.recordCanResend(); } catch { return this.retry('AVAILABILITY', checkpointFailure); }
      return newMutationRetry(sent.failure, sent.retryAfterMs);
    }
    const entity = sent.response.status === request.status ? matchingResource(sent, request) : undefined;
    if (entity) {
      try { await fence.recordProviderId(integerText(entity.id)); }
      catch { /* The provider response already identifies the resource. */ }
      return this.created(call, sent, request, entity);
    }
    if (sent.outcome !== 'success' && !prior && definiteNewRefusal(sent)) {
      try { await fence.recordCanResend(); } catch { return this.retry('AVAILABILITY', checkpointFailure); }
      const branch = request.hasNotFound && sent.outcome === 'notFound' ? 'notFound' : 'providerRejected';
      return newMutationBranch(branch, this.empty, this.client.receipt(call, sent.response), sent.failure);
    }
    return this.retry('TRANSPORT', 'Zendesk write outcome is unconfirmed', sent.outcome === 'success' ? undefined : sent.retryAfterMs);
  }

  private created<Entity extends Resource>(call: Call, exchange: ZendeskExchange, request: Creation<Entity, Output>,
    entity: Entity): MutationAttempt<Output> {
    return newMutationBranch(request.branch, request.convert(entity), this.client.receipt(call, exchange.response, entity.id));
  }
}

function definiteNewRefusal(result: ZendeskExchange): boolean {
  return isDefiniteRefusal(result) && !!result.response.hasReadableError && !result.response.hasOtherProviderIdentity;
}

function matchingResource<Entity, Output>(exchange: ZendeskExchange, request: Creation<Entity, Output>): Entity | undefined {
  if (exchange.outcome !== 'success') return undefined;
  try {
    const entity = request.decode(exchange.response.body);
    return request.matches(entity) ? entity : undefined;
  } catch { return undefined; }
}

function document(value: unknown): Document {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new Error('Expected Zendesk object');
  return value as Document;
}

function documentJSON(body: Uint8Array): Document {
  return document(parseJSONNumberTokens(Buffer.from(body).toString('utf8')));
}

function array(value: unknown): unknown[] {
  if (!Array.isArray(value)) throw new Error('Expected Zendesk array');
  return value;
}

function string(value: unknown): string {
  if (value == null) return '';
  if (typeof value !== 'string') throw new Error('Expected Zendesk string');
  return value;
}

function strings(value: unknown): string[] {
  return value == null ? [] : array(value).map(string);
}

function boolean(value: unknown): boolean {
  if (value == null) return false;
  if (typeof value !== 'boolean') throw new Error('Expected Zendesk boolean');
  return value;
}

function integer(value: unknown): SignedInteger { return decodeSignedInteger(value ?? 0); }

function nonnegative(value: unknown): SignedInteger {
  const count = integer(value);
  if (BigInt(integerText(count)) < 0n) throw new Error('Zendesk returned a negative count');
  return count;
}

function pageQuery(size = 0, cursor = ''): { size: number; parameters: QueryParameters } | undefined {
  if (!Number.isInteger(size) || size < 0 || size > 100 || Buffer.byteLength(cursor) > 2048 || /[\r\n\t]/u.test(cursor)) return undefined;
  const limit = size || 25;
  return { size: limit, parameters: { 'page[size]': String(limit), ...(cursor ? { 'page[after]': cursor } : {}) } };
}

function page<Entity>(row: Document, key: string, limit: number,
  decode: (value: unknown) => Entity): { items: Entity[]; nextCursor: string } {
  const rows = array(row[key]);
  const meta = row.meta == null ? {} : document(row.meta);
  const hasMore = boolean(meta.has_more);
  const cursor = string(meta.after_cursor);
  if (rows.length > limit || (hasMore && !cursor)) throw new Error('Zendesk cursor page is unconfirmed');
  return { items: rows.map(decode), nextCursor: hasMore ? cursor : '' };
}

const zeroUser: models.User = { id: 0, name: '', suspended: false };
const zeroOrganization: models.Organization = { id: 0, name: '', sharedTickets: false, sharedComments: false };
const zeroField: models.TicketField = { id: 0, title: '', type: '', active: false, required: false };
const zeroTicket: models.Ticket = { id: 0, agentUrl: '', status: '', createdAt: '0001-01-01T00:00:00Z', updatedAt: '0001-01-01T00:00:00Z' };

function user(value: unknown): models.User {
  const row = document(value);
  const id = integer(row.id);
  const name = string(row.name);
  if (!isPositiveInteger(id) || !name.trim()) throw new Error('Zendesk user is missing its ID or name');
  const email = string(row.email), externalId = string(row.external_id), role = string(row.role), phone = string(row.phone);
  const organizationId = integer(row.organization_id), tags = strings(row.tags);
  return { id, name, suspended: boolean(row.suspended), ...(email ? { email } : {}), ...(externalId ? { externalId } : {}),
    ...(role ? { role } : {}), ...(phone ? { phone } : {}), ...(organizationId ? { organizationId } : {}),
    ...(tags.length ? { tags } : {}) };
}

function organization(value: unknown): models.Organization {
  const row = document(value);
  const id = integer(row.id);
  const name = string(row.name);
  if (!isPositiveInteger(id) || !name.trim()) throw new Error('Zendesk organization is missing its ID or name');
  const externalId = string(row.external_id), domainNames = strings(row.domain_names), tags = strings(row.tags), groupId = integer(row.group_id);
  return { id, name, sharedTickets: boolean(row.shared_tickets), sharedComments: boolean(row.shared_comments),
    ...(externalId ? { externalId } : {}), ...(domainNames.length ? { domainNames } : {}),
    ...(tags.length ? { tags } : {}), ...(groupId ? { groupId } : {}) };
}

function ticketField(value: unknown): models.TicketField {
  const row = document(value);
  const id = integer(row.id), title = string(row.title), type = string(row.type);
  if (!isPositiveInteger(id) || !title.trim() || !type.trim()) throw new Error('Zendesk ticket field is missing its ID, title, or type');
  return { id, title, type, active: boolean(row.active), required: boolean(row.required) };
}

function readEntity<Entity extends Resource>(row: Document, key: string, decode: (value: unknown) => Entity,
  expected: SignedInteger): Entity {
  const entity = decode(row[key]);
  if (integerText(entity.id) !== integerText(expected)) throw new Error('Zendesk returned a different resource');
  return entity;
}

function noContent<Output>(response: ZendeskResponse, output: Output): Output {
  if (response.status !== 204) throw new Error('Zendesk did not acknowledge deletion');
  return output;
}

function validDomains(domains: readonly string[] | undefined): boolean {
  return domains === undefined || domains.every(domain => !!domain.trim() && Buffer.byteLength(domain) <= 255 && !/[ \r\n\t]/u.test(domain));
}

function validTags(tags: readonly string[] | undefined): boolean {
  return tags === undefined || tags.every(tag => !!tag.trim() && Buffer.byteLength(tag) <= 255);
}

function validExternalId(value: string): boolean {
  return !!value.trim() && Buffer.byteLength(value) <= 255 && !/[\r\n\t]/u.test(value);
}

function equalFold(first: string, second: string): boolean {
  const left = [...first], right = [...second];
  return left.length === right.length && left.every((value, index) => {
    const other = right[index]!;
    return value === other || value.toLowerCase() === other.toLowerCase()
      || (value !== 'ı' && other !== 'ı' && value.toUpperCase() === other.toUpperCase());
  });
}

function replacement(fields: Document): Document {
  return Object.fromEntries(Object.entries(fields).filter(([, value]) => value !== undefined));
}

function providerIdPath(id: string): string {
  return encodeURIComponent(id).replace(/%(24|26|2B|3A|3D|40)/gu, hex => String.fromCharCode(parseInt(hex.slice(1), 16)))
    .replace(/[!'()*]/gu, value => '%' + value.charCodeAt(0).toString(16).toUpperCase());
}

/** List one bounded cursor page of tickets available to the agent. */
export class ListTicketsOperation extends ZendeskQuery<models.ListTicketsInput, models.ListTicketsOutput> {
  protected readonly operation = 'listTickets';
  protected readonly contract = definitions.ListTicketsDefinition;
  protected readonly empty: models.ListTicketsOutput = { tickets: [], nextCursor: '' };

  /** Execute listTickets inside a Dex Step. */
  async invoke(call: Call, input: models.ListTicketsInput): Promise<QueryAttempt<models.ListTicketsOutput>> {
    const pagination = pageQuery(input.pageSize, input.cursor);
    if (!pagination) return this.defect();
    return this.read(call, '/tickets', 'listed', row => {
      const { items, nextCursor } = page(row, 'tickets', pagination.size, value => decodeTicketWire(value, this.client.agentTicketURL));
      return { tickets: items, nextCursor };
    }, pagination.parameters);
  }
}

/** Soft-delete one ticket by ID when the connection has delete permission. */
export class DeleteTicketOperation extends ZendeskMutation<models.DeleteTicketInput, models.DeleteTicketOutput> {
  protected readonly operation = 'deleteTicket';
  protected readonly contract = definitions.DeleteTicketDefinition;
  protected readonly empty: models.DeleteTicketOutput = { ticketId: 0 };

  /** Execute deleteTicket inside a Dex Step. */
  async invoke(call: Call, input: models.DeleteTicketInput): Promise<MutationAttempt<models.DeleteTicketOutput>> {
    const identity = input.ticketId;
    if (!isPositiveInteger(identity)) return this.defect();
    return this.write(call, 'DELETE', `/tickets/${integerText(identity)}`, identity, 'deleted',
      response => noContent(response, { ticketId: identity }));
  }
}

/** Recover one suspended ticket, assigning the authenticated agent as requester. */
export class RecoverSuspendedTicketOperation extends ZendeskLimitedWrite<models.RecoverSuspendedTicketInput, models.RecoverSuspendedTicketOutput> {
  protected readonly operation = 'recoverSuspendedTicket';
  protected readonly contract = definitions.RecoverSuspendedTicketDefinition;
  protected readonly empty: models.RecoverSuspendedTicketOutput = { ticket: zeroTicket };

  /** Execute recoverSuspendedTicket inside a Dex Step. */
  async invoke(call: Call, input: models.RecoverSuspendedTicketInput): Promise<MutationAttempt<models.RecoverSuspendedTicketOutput>> {
    const identity = input.suspendedTicketId;
    if (!isPositiveInteger(identity)) return this.defect();
    return this.create<models.Ticket>(call, {
      method: 'PUT', path: `/suspended_tickets/${integerText(identity)}/recover`, status: 200, branch: 'recovered',
      idPath: id => '/tickets/' + id,
      decode: response => decodeTicketWire(documentJSON(response).ticket, this.client.agentTicketURL),
      convert: ticket => ({ ticket }), matches: () => true, hasNotFound: true,
    });
  }
}

/** List one cursor page of system and custom ticket fields visible to the agent. */
export class ListTicketFieldsOperation extends ZendeskQuery<models.ListTicketFieldsInput, models.ListTicketFieldsOutput> {
  protected readonly operation = 'listTicketFields';
  protected readonly contract = definitions.ListTicketFieldsDefinition;
  protected readonly empty: models.ListTicketFieldsOutput = { fields: [], nextCursor: '' };

  /** Execute listTicketFields inside a Dex Step. */
  async invoke(call: Call, input: models.ListTicketFieldsInput): Promise<QueryAttempt<models.ListTicketFieldsOutput>> {
    const pagination = pageQuery(input.pageSize, input.cursor);
    if (!pagination) return this.defect();
    return this.read(call, '/ticket_fields', 'listed', row => {
      const { items, nextCursor } = page(row, 'ticket_fields', pagination.size, ticketField);
      return { fields: items, nextCursor };
    }, pagination.parameters);
  }
}

/** Read one ticket field by its numeric Zendesk ID. */
export class GetTicketFieldOperation extends ZendeskQuery<models.GetTicketFieldInput, models.GetTicketFieldOutput> {
  protected readonly operation = 'getTicketField';
  protected readonly contract = definitions.GetTicketFieldDefinition;
  protected readonly empty: models.GetTicketFieldOutput = { field: zeroField };

  /** Execute getTicketField inside a Dex Step. */
  async invoke(call: Call, input: models.GetTicketFieldInput): Promise<QueryAttempt<models.GetTicketFieldOutput>> {
    const identity = input.fieldId;
    if (!isPositiveInteger(identity)) return this.defect();
    return this.read(call, `/ticket_fields/${integerText(identity)}`, 'found',
      row => ({ field: readEntity(row, 'ticket_field', ticketField, identity) }), undefined, true);
  }
}

/** List one cursor page of users visible to the authenticated agent. */
export class ListUsersOperation extends ZendeskQuery<models.ListUsersInput, models.ListUsersOutput> {
  protected readonly operation = 'listUsers';
  protected readonly contract = definitions.ListUsersDefinition;
  protected readonly empty: models.ListUsersOutput = { users: [], nextCursor: '' };

  /** Execute listUsers inside a Dex Step. */
  async invoke(call: Call, input: models.ListUsersInput): Promise<QueryAttempt<models.ListUsersOutput>> {
    const pagination = pageQuery(input.pageSize, input.cursor);
    if (!pagination) return this.defect();
    return this.read(call, '/users', 'listed', row => {
      const { items, nextCursor } = page(row, 'users', pagination.size, user);
      return { users: items, nextCursor };
    }, pagination.parameters);
  }
}

/** Read one user by numeric Zendesk ID. */
export class GetUserOperation extends ZendeskQuery<models.GetUserInput, models.GetUserOutput> {
  protected readonly operation = 'getUser';
  protected readonly contract = definitions.GetUserDefinition;
  protected readonly empty: models.GetUserOutput = { user: zeroUser };

  /** Execute getUser inside a Dex Step. */
  async invoke(call: Call, input: models.GetUserInput): Promise<QueryAttempt<models.GetUserOutput>> {
    const identity = input.userId;
    if (!isPositiveInteger(identity)) return this.defect();
    return this.read(call, `/users/${integerText(identity)}`, 'found',
      row => ({ user: readEntity(row, 'user', user, identity) }), undefined, true);
  }
}

/** Search users by a nonempty Zendesk query using offset pagination. */
export class SearchUsersOperation extends ZendeskQuery<models.SearchUsersInput, models.SearchUsersOutput> {
  protected readonly operation = 'searchUsers';
  protected readonly contract = definitions.SearchUsersDefinition;
  protected readonly empty: models.SearchUsersOutput = { users: [], nextPage: 0 };

  /** Execute searchUsers inside a Dex Step. */
  async invoke(call: Call, input: models.SearchUsersInput): Promise<QueryAttempt<models.SearchUsersOutput>> {
    const text = input.query.trim(), pageNumber = input.page ?? 0, pageSize = input.pageSize ?? 0;
    if (!text || Buffer.byteLength(text) > 512 || /[\r\n]/u.test(text)
      || !Number.isInteger(pageNumber) || pageNumber < 0 || pageNumber > 400
      || !Number.isInteger(pageSize) || pageSize < 0 || pageSize > 100) return this.defect();
    const current = pageNumber || 1, size = pageSize || 25;
    if (current * size > 10000) return this.defect();
    return this.read(call, '/users/search', 'searched', row => {
      const users = array(row.users), next = string(row.next_page);
      if (users.length > size) throw new Error('Zendesk returned too many users');
      return { users: users.map(user), nextPage: next && current * size < 10000 ? current + 1 : 0 };
    }, { query: text, page: String(current), per_page: String(size) });
  }
}

/** Create an end user with an optional external ID; blank derives one from the Dex call ID for retry reconciliation. */
export class CreateUserOperation extends ZendeskLimitedWrite<models.CreateUserInput, models.CreateUserOutput> {
  protected readonly operation = 'createUser';
  protected readonly contract = definitions.CreateUserDefinition;
  protected readonly empty: models.CreateUserOutput = { user: zeroUser };

  /** Execute createUser inside a Dex Step. */
  async invoke(call: Call, input: models.CreateUserInput): Promise<MutationAttempt<models.CreateUserOutput>> {
    const externalId = input.externalId || `dex-${call.id}`;
    if (!input.name.trim() || !isBareEmailAddress(input.email) || !validExternalId(externalId)) return this.defect();
    return this.create<models.User>(call, {
      method: 'POST', path: '/users', status: 201, branch: 'created',
      idPath: id => '/users/' + providerIdPath(id),
      decode: response => user(documentJSON(response).user),
      convert: entity => ({ user: entity }),
      matches: entity => equalFold(entity.externalId ?? '', externalId) && entity.name === input.name
        && equalFold(entity.email ?? '', input.email),
      payload: { user: { name: input.name, email: input.email, external_id: externalId, role: 'end-user' } },
      external: input.externalId ? undefined : {
        path: '/users', query: { external_id: externalId, 'page[size]': '2' },
        decode: response => page(documentJSON(response), 'users', 2, user).items,
        matchesExternalId: entity => equalFold(entity.externalId ?? '', externalId),
      },
    });
  }
}

/** Replace selected end-user profile fields by user ID. */
export class UpdateUserOperation extends ZendeskMutation<models.UpdateUserInput, models.UpdateUserOutput> {
  protected readonly operation = 'updateUser';
  protected readonly contract = definitions.UpdateUserDefinition;
  protected readonly empty: models.UpdateUserOutput = { user: zeroUser };

  /** Execute updateUser inside a Dex Step. */
  async invoke(call: Call, input: models.UpdateUserInput): Promise<MutationAttempt<models.UpdateUserOutput>> {
    const identity = input.userId;
    const update = replacement({ name: input.name, phone: input.phone, tags: input.tags, suspended: input.suspended });
    if (!isPositiveInteger(identity) || !Object.keys(update).length || (input.name !== undefined && !input.name.trim())
      || !validTags(input.tags)) return this.defect();
    return this.write(call, 'PUT', `/users/${integerText(identity)}`, identity, 'updated',
      response => ({ user: readEntity(documentJSON(response.body), 'user', user, identity) }), { user: update });
  }
}

/** Delete one user by ID; Zendesk does not allow recovery. */
export class DeleteUserOperation extends ZendeskMutation<models.DeleteUserInput, models.DeleteUserOutput> {
  protected readonly operation = 'deleteUser';
  protected readonly contract = definitions.DeleteUserDefinition;
  protected readonly empty: models.DeleteUserOutput = { userId: 0 };

  /** Execute deleteUser inside a Dex Step. */
  async invoke(call: Call, input: models.DeleteUserInput): Promise<MutationAttempt<models.DeleteUserOutput>> {
    const identity = input.userId;
    if (!isPositiveInteger(identity)) return this.defect();
    return this.write(call, 'DELETE', `/users/${integerText(identity)}`, identity, 'deleted', response => {
      const deleted = document(documentJSON(response.body).user);
      if (response.status !== 200 || integerText(integer(deleted.id)) !== integerText(identity) || deleted.active !== false) {
        throw new Error('Zendesk did not confirm the user deletion');
      }
      return { userId: identity };
    });
  }
}

/** List one cursor page of organizations visible to the connection's agent. */
export class ListOrganizationsOperation extends ZendeskQuery<models.ListOrganizationsInput, models.ListOrganizationsOutput> {
  protected readonly operation = 'listOrganizations';
  protected readonly contract = definitions.ListOrganizationsDefinition;
  protected readonly empty: models.ListOrganizationsOutput = { organizations: [], nextCursor: '' };

  /** Execute listOrganizations inside a Dex Step. */
  async invoke(call: Call, input: models.ListOrganizationsInput): Promise<QueryAttempt<models.ListOrganizationsOutput>> {
    const pagination = pageQuery(input.pageSize, input.cursor);
    if (!pagination) return this.defect();
    return this.read(call, '/organizations', 'listed', row => {
      const { items, nextCursor } = page(row, 'organizations', pagination.size, organization);
      return { organizations: items, nextCursor };
    }, pagination.parameters);
  }
}

/** Read Zendesk's approximate organization count. */
export class CountOrganizationsOperation extends ZendeskQuery<models.CountOrganizationsInput, models.CountOrganizationsOutput> {
  protected readonly operation = 'countOrganizations';
  protected readonly contract = definitions.CountOrganizationsDefinition;
  protected readonly empty: models.CountOrganizationsOutput = { count: 0 };

  /** Execute countOrganizations inside a Dex Step. */
  async invoke(call: Call, input: models.CountOrganizationsInput): Promise<QueryAttempt<models.CountOrganizationsOutput>> {
    void input;
    return this.read(call, '/organizations/count', 'counted',
      row => ({ count: nonnegative(document(row.count).value) }));
  }
}

/** Read one organization by its numeric Zendesk ID. */
export class GetOrganizationOperation extends ZendeskQuery<models.GetOrganizationInput, models.GetOrganizationOutput> {
  protected readonly operation = 'getOrganization';
  protected readonly contract = definitions.GetOrganizationDefinition;
  protected readonly empty: models.GetOrganizationOutput = { organization: zeroOrganization };

  /** Execute getOrganization inside a Dex Step. */
  async invoke(call: Call, input: models.GetOrganizationInput): Promise<QueryAttempt<models.GetOrganizationOutput>> {
    const identity = input.organizationId;
    if (!isPositiveInteger(identity)) return this.defect();
    return this.read(call, `/organizations/${integerText(identity)}`, 'found',
      row => ({ organization: readEntity(row, 'organization', organization, identity) }), undefined, true);
  }
}

/** Read ticket and user counts related to one organization. */
export class GetOrganizationRelatedOperation extends ZendeskQuery<models.GetOrganizationRelatedInput, models.GetOrganizationRelatedOutput> {
  protected readonly operation = 'getOrganizationRelated';
  protected readonly contract = definitions.GetOrganizationRelatedDefinition;
  protected readonly empty: models.GetOrganizationRelatedOutput = { ticketsCount: 0, usersCount: 0 };

  /** Execute getOrganizationRelated inside a Dex Step. */
  async invoke(call: Call, input: models.GetOrganizationRelatedInput): Promise<QueryAttempt<models.GetOrganizationRelatedOutput>> {
    const identity = input.organizationId;
    if (!isPositiveInteger(identity)) return this.defect();
    return this.read(call, `/organizations/${integerText(identity)}/related`, 'found', row => {
      const related = document(row.organization_related);
      return {
        ticketsCount: nonnegative(related.tickets_count),
        usersCount: nonnegative(related.users_count),
      };
    }, undefined, true);
  }
}

/** List one cursor page of organizations associated with a user. */
export class ListUserOrganizationsOperation extends ZendeskQuery<models.ListUserOrganizationsInput, models.ListUserOrganizationsOutput> {
  protected readonly operation = 'listUserOrganizations';
  protected readonly contract = definitions.ListUserOrganizationsDefinition;
  protected readonly empty: models.ListUserOrganizationsOutput = { organizations: [], nextCursor: '' };

  /** Execute listUserOrganizations inside a Dex Step. */
  async invoke(call: Call, input: models.ListUserOrganizationsInput): Promise<QueryAttempt<models.ListUserOrganizationsOutput>> {
    const size = input.pageSize === undefined ? 0 : Number(integerText(input.pageSize));
    const pagination = pageQuery(size, input.cursor);
    if (!pagination || !isPositiveInteger(input.userId)) return this.defect();
    return this.read(call, `/users/${integerText(input.userId)}/organizations`, 'listed', row => {
      const { items, nextCursor } = page(row, 'organizations', pagination.size, organization);
      return { organizations: items, nextCursor };
    }, pagination.parameters, true);
  }
}

/** Read ticket and subscription counts related to one user. */
export class GetUserRelatedOperation extends ZendeskQuery<models.GetUserRelatedInput, models.GetUserRelatedOutput> {
  protected readonly operation = 'getUserRelated';
  protected readonly contract = definitions.GetUserRelatedDefinition;
  protected readonly empty: models.GetUserRelatedOutput = { assignedTickets: 0, requestedTickets: 0, ccdTickets: 0, organizationSubscriptions: 0 };

  /** Execute getUserRelated inside a Dex Step. */
  async invoke(call: Call, input: models.GetUserRelatedInput): Promise<QueryAttempt<models.GetUserRelatedOutput>> {
    const identity = input.userId;
    if (!isPositiveInteger(identity)) return this.defect();
    return this.read(call, `/users/${integerText(identity)}/related`, 'found', row => {
      const related = document(row.user_related);
      return {
        assignedTickets: nonnegative(related.assigned_tickets),
        requestedTickets: nonnegative(related.requested_tickets),
        ccdTickets: nonnegative(related.ccd_tickets),
        organizationSubscriptions: nonnegative(related.organization_subscriptions),
      };
    }, undefined, true);
  }
}

/** Create an organization with an optional external ID; blank derives one from the Dex call ID for exact retry read-back. */
export class CreateOrganizationOperation extends ZendeskLimitedWrite<models.CreateOrganizationInput, models.CreateOrganizationOutput> {
  protected readonly operation = 'createOrganization';
  protected readonly contract = definitions.CreateOrganizationDefinition;
  protected readonly empty: models.CreateOrganizationOutput = { organization: zeroOrganization };

  /** Execute createOrganization inside a Dex Step. */
  async invoke(call: Call, input: models.CreateOrganizationInput): Promise<MutationAttempt<models.CreateOrganizationOutput>> {
    const externalId = input.externalId || `dex-${call.id}`;
    if (!input.name.trim() || !validExternalId(externalId) || !validDomains(input.domainNames)) return this.defect();
    return this.create<models.Organization>(call, {
      method: 'POST', path: '/organizations', status: 201, branch: 'created',
      idPath: id => '/organizations/' + providerIdPath(id),
      decode: response => organization(documentJSON(response).organization),
      convert: entity => ({ organization: entity }),
      matches: entity => equalFold(entity.externalId ?? '', externalId) && entity.name === input.name,
      payload: { organization: replacement({ name: input.name, external_id: externalId, domain_names: input.domainNames }) },
      external: input.externalId ? undefined : {
        path: '/organizations/search', query: { external_id: externalId },
        *decode(response) {
          for (const row of array(documentJSON(response).organizations)) yield organization(row);
        },
        matchesExternalId: entity => equalFold(entity.externalId ?? '', externalId),
      },
    });
  }
}

/** Replace selected organization fields by numeric ID. */
export class UpdateOrganizationOperation extends ZendeskMutation<models.UpdateOrganizationInput, models.UpdateOrganizationOutput> {
  protected readonly operation = 'updateOrganization';
  protected readonly contract = definitions.UpdateOrganizationDefinition;
  protected readonly empty: models.UpdateOrganizationOutput = { organization: zeroOrganization };

  /** Execute updateOrganization inside a Dex Step. */
  async invoke(call: Call, input: models.UpdateOrganizationInput): Promise<MutationAttempt<models.UpdateOrganizationOutput>> {
    const identity = input.organizationId;
    const update = replacement({ name: input.name, domain_names: input.domainNames, tags: input.tags, group_id: input.groupId,
      shared_tickets: input.sharedTickets, shared_comments: input.sharedComments });
    if (!isPositiveInteger(identity) || !Object.keys(update).length || (input.name !== undefined && !input.name.trim())
      || !validDomains(input.domainNames)
      || (input.groupId !== undefined && !isPositiveInteger(input.groupId))) return this.defect();
    return this.write(call, 'PUT', `/organizations/${integerText(identity)}`, identity, 'updated',
      response => ({ organization: readEntity(documentJSON(response.body), 'organization', organization, identity) }),
      { organization: update });
  }
}

/** Delete one organization by numeric ID. */
export class DeleteOrganizationOperation extends ZendeskMutation<models.DeleteOrganizationInput, models.DeleteOrganizationOutput> {
  protected readonly operation = 'deleteOrganization';
  protected readonly contract = definitions.DeleteOrganizationDefinition;
  protected readonly empty: models.DeleteOrganizationOutput = { organizationId: 0 };

  /** Execute deleteOrganization inside a Dex Step. */
  async invoke(call: Call, input: models.DeleteOrganizationInput): Promise<MutationAttempt<models.DeleteOrganizationOutput>> {
    const identity = input.organizationId;
    if (!isPositiveInteger(identity)) return this.defect();
    return this.write(call, 'DELETE', `/organizations/${integerText(identity)}`, identity, 'deleted',
      response => noContent(response, { organizationId: identity }));
  }
}
