// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type CallID, type Failure, type IdempotencyKey, type MutationAttempt, type MutationDefinition,
  type QueryAttempt, type QueryDefinition, type ReceiptDraft,
} from '@superdurable/connectors-sdk';
import {
  CheckpointError, DispatchNotAllowedError, Fence, InsufficientTimeError,
} from '@superdurable/connectors-sdk/singledispatch';
import type { EventbriteClient } from './client.js';
import { prepareRequest, requestProvider, type Exchange } from './transport.js';
import * as contracts from './generated/definitions.js';
import * as models from './generated/models.js';

type Kind = Failure['kind'];
type Document = Record<string, unknown>;
type Decoder<Output> = (value: unknown) => Output;
type Integer = models.SignedInteger;

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const authMessage = 'Eventbrite Private Token is unavailable or invalid';
const utcTimestamp = /^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:[.,](\d+))?Z(?![\s\S])/u;
const entities: Record<string, string> = { '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&#34;' };

abstract class Operation<Output> {
  protected abstract readonly operation: string;
  protected abstract empty(): Output;

  constructor(protected readonly client: EventbriteClient) {
    if (!client) throw new TypeError('Eventbrite client is required');
  }

  protected failure(kind: Kind, message: string): Failure {
    return { kind, provider: 'eventbrite', operation: this.operation, message };
  }
}

abstract class QueryOperation<Output> extends Operation<Output> {
  protected abstract readonly contract: QueryDefinition;

  /** Return the generated Query contract. */
  definition(): QueryDefinition { return this.contract; }

  protected defect(): QueryAttempt<Output> {
    return newQueryBranch('defect', this.empty(), {}, this.failure('VALIDATION', 'Eventbrite input is invalid'));
  }

  protected async read(call: Call, path: string, decode: Decoder<Output>, branch: string): Promise<QueryAttempt<Output>> {
    const result = await this.client.exchange(call, this.operation, path, true);
    if (result.failure) {
      return result.retry ? newQueryRetry(result.failure, result.retryAfterMs)
        : newQueryBranch(result.branch!, this.empty(), {}, result.failure);
    }
    try { return newQueryBranch(branch, decode(decodeBody(result.body!))); }
    catch {
      return newQueryBranch('invalidResponse', this.empty(), {},
        this.failure('PROTOCOL', 'Eventbrite returned invalid metadata'));
    }
  }
}

abstract class MutationOperation<Input, Output> extends Operation<Output> {
  protected abstract readonly contract: MutationDefinition;

  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return this.contract; }

  /** Use the stable call identity for repeated attempts. */
  idempotencyKey(callId: CallID, input: Input): IdempotencyKey {
    void input;
    return callId as unknown as IdempotencyKey;
  }

  protected branch(branch: string, kind: Kind, message: string): MutationAttempt<Output> {
    return newMutationBranch(branch, this.empty(), {}, this.failure(kind, message));
  }

  protected retry(kind: Kind, message: string, delay = 0): MutationAttempt<Output> {
    return newMutationRetry(this.failure(kind, message), delay);
  }

  protected defect(): MutationAttempt<Output> {
    return this.branch('defect', 'VALIDATION', 'Eventbrite input is invalid');
  }

  protected success(call: Call, branch: string, value: Output, identity: string): MutationAttempt<Output> {
    return newMutationBranch(branch, value, receipt(call, identity));
  }

  protected classify(exchange: Exchange, isPublishRead = false): MutationAttempt<Output> | undefined {
    const { status, error, delay } = exchange;
    if (error === 'credential') return this.branch('defect', 'AUTHENTICATION', authMessage);
    if (status === 429) return this.retry('RATE_LIMIT', 'Eventbrite rate limited the request', delay);
    if (error === 'request' || status === 408 || status >= 500)
      return this.retry('AVAILABILITY', 'Eventbrite outcome is not confirmed', delay);
    if (status !== 200) {
      if (!isPublishRead && !isDefiniteRefusal(exchange))
        return this.retry('AVAILABILITY', 'Eventbrite response does not prove refusal', delay);
      if (status === 404) return this.branch('notFound', 'NOT_FOUND', 'Eventbrite resource was not found');
      return this.branch('providerRejected', 'PROVIDER_REJECTION', `Eventbrite rejected HTTP ${status}`);
    }
    if (error === 'tooLarge') {
      if (isPublishRead)
        return this.branch('invalidResponse', 'RESPONSE_TOO_LARGE', 'Eventbrite event response exceeded the limit');
      return this.retry('RESPONSE_TOO_LARGE', 'Eventbrite response exceeded the limit');
    }
    if (error) return this.retry('TRANSPORT', 'Eventbrite response was interrupted');
  }
}

abstract class EventChange<Input> extends MutationOperation<Input, models.EventMetadata> {
  protected empty(): models.EventMetadata { return { id: '', name: '', status: '' }; }

  protected async readEvent(call: Call, path: string, isPublishRead = false):
    Promise<models.EventMetadata | MutationAttempt<models.EventMetadata>> {
    const exchange = await this.client[requestProvider](call, 'GET', path);
    const decision = this.classify(exchange, isPublishRead);
    if (decision) return decision;
    try { return event(decodeBody(exchange.body)); }
    catch { return this.branch('invalidResponse', 'PROTOCOL', 'Eventbrite returned invalid event metadata'); }
  }

  protected async changeState(call: Call, eventId: string, action: string, branch: string, status: string):
    Promise<MutationAttempt<models.EventMetadata>> {
    if (!isId(eventId)) return this.defect();
    const path = eventPath(eventId);
    const isPublish = action === 'publish';
    let current = await this.readEvent(call, path, isPublish);
    if ('kind' in current) return current;
    if (current.status === status) return this.success(call, branch, current, current.id);
    const exchange = await this.client[requestProvider](call, 'POST', path + action + '/');
    const decision = this.classify(exchange);
    if (decision) return decision;
    if (!confirms(exchange.body, branch, !isPublish))
      return this.retry('PROTOCOL', 'Eventbrite did not confirm the requested action');
    current = await this.readEvent(call, path, isPublish);
    if ('kind' in current) {
      if (isPublish && current.kind === 'retry') return current;
      return this.retry('AVAILABILITY', 'Changed event is not yet readable');
    }
    if (current.status !== status)
      return this.retry('AVAILABILITY', 'Requested event state is not yet visible');
    return this.success(call, branch, current, current.id);
  }
}

interface Creation<Output> {
  path: string;
  payload?: object;
  decode: Decoder<Output>;
  readPath: (id: string) => string;
  readDecode?: Decoder<Output>;
}

abstract class LimitedCreate<Input, Output extends { id: string }> extends MutationOperation<Input, Output> {
  protected abstract readonly successBranch: string;

  protected async create(call: Call, creation: Creation<Output>): Promise<MutationAttempt<Output>> {
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = new Fence(call, this.contract.stepDefaults.executeMethodTimeoutMs!, { maxSends }); }
    catch { return this.branch('defect', 'LOCAL_DEFECT', 'Eventbrite dispatch fence is unavailable'); }
    const decision = fence.decide();
    const checkpoint = this.failure('AVAILABILITY', 'Eventbrite dispatch checkpoint is unavailable');
    if (decision.kind === 'failClosed') return newMutationRetry(checkpoint);
    const providerId = decision.marker?.providerId ?? '';
    if (decision.kind === 'readBackRequired' || providerId)
      return this.readBack(call, providerId, creation);
    const prior = decision.priorSendUpperBound ?? 0;
    const send = await this.client[prepareRequest](call, 'POST', creation.path, creation.payload);
    if (!send && !prior) {
      try { await fence.recordNotSent(); }
      catch { return newMutationRetry(checkpoint); }
      return this.branch('defect', 'AUTHENTICATION', authMessage);
    }
    let exchange: Exchange;
    try {
      exchange = await fence.dispatch(send ?? (() => Promise.resolve({
        status: 0, body: new Uint8Array(), delay: 0, error: 'credential',
      })));
    } catch (error) {
      if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError ||
          error instanceof InsufficientTimeError) return newMutationRetry(checkpoint);
      return this.uncertain(call, 'TRANSPORT');
    }
    const { status, error, delay } = exchange;
    const canResend = prior + 1 < maxSends;
    if (error === 'credential') return this.uncertain(call, 'AUTHENTICATION');
    if (status === 429 || status === 503) {
      if (!await recordRefusal(fence)) return newMutationRetry(checkpoint);
      return this.retry(status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Eventbrite did not accept the request', delay);
    }
    if (status < 200 || status >= 300) {
      if (!isDefiniteRefusal(exchange)) return this.unknown(call, canResend, 'AVAILABILITY', delay);
      const isMissingCopy = this.operation === 'copyEvent' && status === 404;
      const kind = isMissingCopy ? 'NOT_FOUND' : 'PROVIDER_REJECTION';
      if (prior) return this.unknown(call, canResend, kind, delay);
      if (!await recordRefusal(fence)) return newMutationRetry(checkpoint);
      return this.branch(isMissingCopy ? 'notFound' : 'providerRejected', kind,
        `Eventbrite refused creation with HTTP ${status}`);
    }
    if (error) return this.unknown(call, canResend, 'PROTOCOL');
    let created: Output;
    try { created = creation.decode(decodeBody(exchange.body)); }
    catch { return this.unknown(call, canResend, 'PROTOCOL'); }
    try { await fence.recordProviderId(created.id); }
    catch { /* The response already identifies the created resource. */ }
    return this.success(call, this.successBranch, created, created.id);
  }

  private async readBack(call: Call, providerId: string, creation: Creation<Output>): Promise<MutationAttempt<Output>> {
    if (!isId(providerId)) return this.uncertain(call, 'PROTOCOL');
    const exchange = await this.client[requestProvider](call, 'GET', creation.readPath(providerId));
    if (exchange.error || exchange.status === 404 || exchange.status === 429 || exchange.status >= 500)
      return this.retry('AVAILABILITY', 'Created Eventbrite resource is not yet readable', exchange.delay);
    if (exchange.status !== 200) return this.uncertain(call, 'PROVIDER_REJECTION', providerId);
    try {
      const decode = creation.readDecode ?? creation.decode;
      const created = decode(decodeBody(exchange.body));
      if (created.id !== providerId) return this.uncertain(call, 'PROTOCOL', providerId);
      return this.success(call, this.successBranch, created, created.id);
    } catch { return this.uncertain(call, 'PROTOCOL', providerId); }
  }

  private unknown(call: Call, canResend: boolean, kind: Kind, delay = 0): MutationAttempt<Output> {
    return canResend ? this.retry(kind, 'Eventbrite creation outcome is unknown', delay) : this.uncertain(call, kind);
  }

  private uncertain(call: Call, kind: Kind, providerId = ''): MutationAttempt<Output> {
    return newMutationUncertain(this.empty(), this.failure(kind, 'Eventbrite creation may have succeeded'),
      receipt(call, providerId));
  }
}

async function recordRefusal(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); return true; }
  catch { return false; }
}

function receipt(call: Call, identity: string): ReceiptDraft {
  return { callId: call.id, provider: 'eventbrite', providerObjectId: identity, observedAt: new Date().toISOString() };
}

function decodeBody(body: Uint8Array): unknown {
  return models.parseJSONNumberTokens(Buffer.from(body).toString('utf8'));
}

function isDocument(value: unknown): value is Document {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function document(value: unknown): Document {
  if (!isDocument(value)) throw new TypeError('Eventbrite JSON object is required');
  return value;
}

function isDefiniteRefusal(exchange: Exchange): boolean {
  if (exchange.error || !refusalStatuses.has(exchange.status)) return false;
  try {
    const body = document(decodeBody(exchange.body));
    return typeof body.error === 'string' && !!body.error && typeof body.error_description === 'string' &&
      !!body.error_description && models.decodeSignedInteger(body.status_code) === exchange.status &&
      body.id == null && body.event == null;
  } catch { return false; }
}

function confirms(body: Uint8Array, field: string, isFlagMap = false): boolean {
  try {
    const answer = document(decodeBody(body));
    return answer[field] === true && (!isFlagMap || Object.values(answer).every(value =>
      value === null || typeof value === 'boolean'));
  } catch { return false; }
}

function isId(value: unknown): value is string {
  return typeof value === 'string' && /^[0-9]{1,24}(?![\s\S])/u.test(value);
}
function text(row: Document, field: string, required = false): string {
  const value = row[field];
  if (value == null && !required) return '';
  if (typeof value !== 'string' || (required && !value)) throw new TypeError('Eventbrite text field is invalid');
  return value;
}
function identity(row: Document, field: string): string {
  const value = row[field];
  if (!isId(value)) throw new TypeError('Eventbrite identity is invalid');
  return value;
}
function integerText(value: Integer): string { return typeof value === 'number' ? String(value) : value.rawJSON; }
function lowerBound(value: unknown, minimum: number): Integer {
  const integer = models.decodeSignedInteger(value);
  if (BigInt(integerText(integer)) < BigInt(minimum)) throw new TypeError('Eventbrite integer is out of range');
  return integer;
}

function event(value: unknown): models.EventMetadata {
  const row = document(value);
  return { id: identity(row, 'id'), name: text(document(row.name ?? {}), 'text'), status: text(row, 'status', true) };
}

function attendee(value: unknown): models.AttendeeMetadata {
  const row = document(value);
  return { id: identity(row, 'id'), eventId: identity(row, 'event_id'), status: text(row, 'status'), createdAt: text(row, 'created') };
}

function order(value: unknown): models.OrderMetadata {
  const row = document(value);
  return { id: identity(row, 'id'), eventId: identity(row, 'event_id'), status: text(row, 'status', true), createdAt: text(row, 'created') };
}

function ticket(value: unknown): models.TicketClassMetadata {
  const row = document(value);
  return { id: identity(row, 'id'), eventId: identity(row, 'event_id'), name: text(row, 'name', true),
    quantityTotal: lowerBound(row.quantity_total ?? 0, 0) };
}

function pageParts<Row>(value: unknown, field: string, decode: Decoder<Row>) {
  const row = document(value);
  const pagination = document(row.pagination);
  const items = row[field];
  if (!Array.isArray(items)) throw new TypeError('Eventbrite page is invalid');
  return { items: items.map(decode), pageNumber: lowerBound(pagination.page_number, 1),
    pageCount: lowerBound(pagination.page_count ?? 0, 0) };
}

function attendees(value: unknown): models.AttendeesPage {
  const { items, ...page } = pageParts(value, 'attendees', attendee);
  return { attendees: items, ...page };
}

function orders(value: unknown): models.OrdersPage {
  const { items, ...page } = pageParts(value, 'orders', order);
  return { orders: items, ...page };
}

function tickets(value: unknown): models.TicketClassesPage {
  const { items, ...page } = pageParts(value, 'ticket_classes', ticket);
  return { ticketClasses: items, ...page };
}

function eventPath(eventId: string): string { return `/events/${eventId}/`; }
function ticketPath(eventId: string, ticketId: string): string { return `/events/${eventId}/ticket_classes/${ticketId}/`; }
function pageNumber(page: number | undefined): number | undefined {
  if (page === undefined || page === 0) return 1;
  if (Number.isInteger(page) && page >= 1 && page <= 10_000) return page;
}

function validName(value: unknown): value is string {
  return typeof value === 'string' && !!value.trim() && Buffer.byteLength(value) <= 255 &&
    !/(?:[\uD800-\uDBFF](?![\uDC00-\uDFFF])|(?<![\uD800-\uDBFF])[\uDC00-\uDFFF])/.test(value);
}

function escapeHTML(value: string): string {
  return value.replace(/[&<>'"]/g, character => entities[character]!);
}

function timestamp(value: string): bigint | undefined {
  const match = utcTimestamp.exec(value);
  if (!match) return;
  const iso = match[1] + '.000Z';
  const clock = Date.parse(iso);
  if (!Number.isFinite(clock) || new Date(clock).toISOString() !== iso) return;
  return BigInt(clock) * 1_000_000n + BigInt((match[2] ?? '').padEnd(9, '0').slice(0, 9));
}

function validSchedule(input: models.CreateEventInput): boolean {
  if (!input.timezone || !/^[A-Z]{3}(?![\s\S])/u.test(input.currency)) return false;
  const start = timestamp(input.startUtc);
  const end = timestamp(input.endUtc);
  if (start === undefined || end === undefined || end <= start) return false;
  if (input.timezone === 'Local') return true;
  if (!/^[A-Za-z_][A-Za-z0-9+_/.-]*(?![\s\S])/u.test(input.timezone)) return false;
  try { new Intl.DateTimeFormat('en', { timeZone: input.timezone }); return true; }
  catch { return false; }
}

/** Read one event's ID, name, and status. */
export class GetEventOperation extends QueryOperation<models.EventMetadata> {
  protected readonly operation = 'getEvent';
  protected readonly contract = contracts.GetEventDefinition;
  protected empty(): models.EventMetadata { return { id: '', name: '', status: '' }; }

  /** Read one event's ID, name, and status. */
  async invoke(call: Call, input: models.GetEventInput): Promise<QueryAttempt<models.EventMetadata>> {
    if (!isId(input.eventId)) return this.defect();
    return this.read(call, eventPath(input.eventId), event, 'found');
  }
}

/** Publish one draft event and confirm its live status. */
export class PublishEventOperation extends EventChange<models.PublishEventInput> {
  protected readonly operation = 'publishEvent';
  protected readonly contract = contracts.PublishEventDefinition;

  /** Publish one draft event and confirm its live status. */
  async invoke(call: Call, input: models.PublishEventInput): Promise<MutationAttempt<models.EventMetadata>> {
    return this.changeState(call, input.eventId, 'publish', 'published', 'live');
  }
}

/** Create one draft event in an organization. */
export class CreateEventOperation extends LimitedCreate<models.CreateEventInput, models.EventMetadata> {
  protected readonly operation = 'createEvent';
  protected readonly contract = contracts.CreateEventDefinition;
  protected readonly successBranch = 'created';
  protected empty(): models.EventMetadata { return { id: '', name: '', status: '' }; }

  /** Create one draft event in an organization. */
  async invoke(call: Call, input: models.CreateEventInput): Promise<MutationAttempt<models.EventMetadata>> {
    if (!isId(input.organizationId) || !validName(input.name) || !validSchedule(input)) return this.defect();
    const payload = { event: {
      name: { html: escapeHTML(input.name) },
      start: { utc: input.startUtc, timezone: input.timezone },
      end: { utc: input.endUtc, timezone: input.timezone },
      currency: input.currency,
    } };
    return this.create(call, { path: `/organizations/${input.organizationId}/events/`, payload,
      decode: event, readPath: eventPath });
  }
}

/** Copy an event into a new draft event with a new ID. */
export class CopyEventOperation extends LimitedCreate<models.CopyEventInput, models.EventMetadata> {
  protected readonly operation = 'copyEvent';
  protected readonly contract = contracts.CopyEventDefinition;
  protected readonly successBranch = 'copied';
  protected empty(): models.EventMetadata { return { id: '', name: '', status: '' }; }

  /** Copy an event into a new draft event with a new ID. */
  async invoke(call: Call, input: models.CopyEventInput): Promise<MutationAttempt<models.EventMetadata>> {
    if (!isId(input.eventId)) return this.defect();
    return this.create(call, { path: eventPath(input.eventId) + 'copy/', decode: event, readPath: eventPath });
  }
}

/** Replace one event's name with the requested text. */
export class UpdateEventOperation extends EventChange<models.UpdateEventInput> {
  protected readonly operation = 'updateEvent';
  protected readonly contract = contracts.UpdateEventDefinition;

  /** Replace one event's name with the requested text. */
  async invoke(call: Call, input: models.UpdateEventInput): Promise<MutationAttempt<models.EventMetadata>> {
    if (!isId(input.eventId) || !validName(input.name)) return this.defect();
    const path = eventPath(input.eventId);
    let current = await this.readEvent(call, path);
    if ('kind' in current) return current;
    if (current.name === input.name) return this.success(call, 'updated', current, current.id);
    const payload = { event: { name: { html: escapeHTML(input.name) } } };
    const exchange = await this.client[requestProvider](call, 'POST', path, payload);
    const decision = this.classify(exchange);
    if (decision) return decision;
    try {
      if (event(decodeBody(exchange.body)).id !== input.eventId) throw new TypeError('Event ID does not match');
    } catch { return this.retry('PROTOCOL', 'Eventbrite update response was unconfirmed'); }
    current = await this.readEvent(call, path);
    if ('kind' in current || current.name !== input.name)
      return this.retry('AVAILABILITY', 'Updated event name is not yet visible');
    return this.success(call, 'updated', current, current.id);
  }
}

/** Remove one live event from publication after checking its current status. */
export class UnpublishEventOperation extends EventChange<models.UnpublishEventInput> {
  protected readonly operation = 'unpublishEvent';
  protected readonly contract = contracts.UnpublishEventDefinition;

  /** Remove one live event from publication after checking its current status. */
  async invoke(call: Call, input: models.UnpublishEventInput): Promise<MutationAttempt<models.EventMetadata>> {
    return this.changeState(call, input.eventId, 'unpublish', 'unpublished', 'draft');
  }
}

/** Cancel one event after checking its current status. */
export class CancelEventOperation extends EventChange<models.CancelEventInput> {
  protected readonly operation = 'cancelEvent';
  protected readonly contract = contracts.CancelEventDefinition;

  /** Cancel one event after checking its current status. */
  async invoke(call: Call, input: models.CancelEventInput): Promise<MutationAttempt<models.EventMetadata>> {
    return this.changeState(call, input.eventId, 'cancel', 'canceled', 'canceled');
  }
}

/** Delete an event, treating an already absent event as deleted. */
export class DeleteEventOperation extends MutationOperation<models.DeleteEventInput, models.DeletedEvent> {
  protected readonly operation = 'deleteEvent';
  protected readonly contract = contracts.DeleteEventDefinition;
  protected empty(): models.DeletedEvent { return { eventId: '', deleted: false }; }

  /** Delete an event, treating an already absent event as deleted. */
  async invoke(call: Call, input: models.DeleteEventInput): Promise<MutationAttempt<models.DeletedEvent>> {
    if (!isId(input.eventId)) return this.defect();
    const exchange = await this.client[requestProvider](call, 'DELETE', eventPath(input.eventId));
    if (exchange.status !== 204 && !(exchange.status === 404 && isDefiniteRefusal(exchange))) {
      const decision = this.classify(exchange);
      if (decision) return decision;
      if (!confirms(exchange.body, 'deleted')) return this.retry('PROTOCOL', 'Eventbrite did not confirm deletion');
    }
    return this.success(call, 'deleted', { eventId: input.eventId, deleted: true }, input.eventId);
  }
}

/** List one page of attendee identities and statuses for an event. */
export class ListAttendeesByEventOperation extends QueryOperation<models.AttendeesPage> {
  protected readonly operation = 'listAttendeesByEvent';
  protected readonly contract = contracts.ListAttendeesByEventDefinition;
  protected empty(): models.AttendeesPage { return { attendees: [], pageNumber: 0, pageCount: 0 }; }

  /** List one page of attendee identities and statuses for an event. */
  async invoke(call: Call, input: models.ListAttendeesByEventInput): Promise<QueryAttempt<models.AttendeesPage>> {
    const page = pageNumber(input.page);
    if (!isId(input.eventId) || page === undefined) return this.defect();
    return this.read(call, `/events/${input.eventId}/attendees/?page=${page}`, attendees, 'listed');
  }
}

/** List one page of attendee identities and statuses across an organization. */
export class ListAttendeesByOrganizationOperation extends QueryOperation<models.AttendeesPage> {
  protected readonly operation = 'listAttendeesByOrganization';
  protected readonly contract = contracts.ListAttendeesByOrganizationDefinition;
  protected empty(): models.AttendeesPage { return { attendees: [], pageNumber: 0, pageCount: 0 }; }

  /** List one page of attendee identities and statuses across an organization. */
  async invoke(call: Call, input: models.ListAttendeesByOrganizationInput): Promise<QueryAttempt<models.AttendeesPage>> {
    const page = pageNumber(input.page);
    if (!isId(input.organizationId) || page === undefined) return this.defect();
    return this.read(call, `/organizations/${input.organizationId}/attendees/?page=${page}`, attendees, 'listed');
  }
}

/** Read one order's ID, event ID, status, and creation time without purchaser details. */
export class GetOrderOperation extends QueryOperation<models.OrderMetadata> {
  protected readonly operation = 'getOrder';
  protected readonly contract = contracts.GetOrderDefinition;
  protected empty(): models.OrderMetadata { return { id: '', eventId: '', status: '', createdAt: '' }; }

  /** Read one order's ID, event ID, status, and creation time without purchaser details. */
  async invoke(call: Call, input: models.GetOrderInput): Promise<QueryAttempt<models.OrderMetadata>> {
    if (!isId(input.orderId)) return this.defect();
    return this.read(call, `/orders/${input.orderId}/`, order, 'found');
  }
}

/** List one page of order identities and statuses for an event. */
export class ListOrdersByEventOperation extends QueryOperation<models.OrdersPage> {
  protected readonly operation = 'listOrdersByEvent';
  protected readonly contract = contracts.ListOrdersByEventDefinition;
  protected empty(): models.OrdersPage { return { orders: [], pageNumber: 0, pageCount: 0 }; }

  /** List one page of order identities and statuses for an event. */
  async invoke(call: Call, input: models.ListOrdersByEventInput): Promise<QueryAttempt<models.OrdersPage>> {
    const page = pageNumber(input.page);
    if (!isId(input.eventId) || page === undefined) return this.defect();
    return this.read(call, `/events/${input.eventId}/orders/?page=${page}`, orders, 'listed');
  }
}

/** List one page of order identities and statuses across an organization. */
export class ListOrdersByOrganizationOperation extends QueryOperation<models.OrdersPage> {
  protected readonly operation = 'listOrdersByOrganization';
  protected readonly contract = contracts.ListOrdersByOrganizationDefinition;
  protected empty(): models.OrdersPage { return { orders: [], pageNumber: 0, pageCount: 0 }; }

  /** List one page of order identities and statuses across an organization. */
  async invoke(call: Call, input: models.ListOrdersByOrganizationInput): Promise<QueryAttempt<models.OrdersPage>> {
    const page = pageNumber(input.page);
    if (!isId(input.organizationId) || page === undefined) return this.defect();
    return this.read(call, `/organizations/${input.organizationId}/orders/?page=${page}`, orders, 'listed');
  }
}

/** Retrieve one ticket class identity, name, and quantity. */
export class GetTicketClassOperation extends QueryOperation<models.TicketClassMetadata> {
  protected readonly operation = 'getTicketClass';
  protected readonly contract = contracts.GetTicketClassDefinition;
  protected empty(): models.TicketClassMetadata { return { id: '', eventId: '', name: '', quantityTotal: 0 }; }

  /** Retrieve one ticket class identity, name, and quantity. */
  async invoke(call: Call, input: models.GetTicketClassInput): Promise<QueryAttempt<models.TicketClassMetadata>> {
    if (!isId(input.eventId) || !isId(input.ticketClassId)) return this.defect();
    return this.read(call, ticketPath(input.eventId, input.ticketClassId), ticket, 'found');
  }
}

/** List one event's ticket classes with pagination. */
export class ListTicketClassesOperation extends QueryOperation<models.TicketClassesPage> {
  protected readonly operation = 'listTicketClasses';
  protected readonly contract = contracts.ListTicketClassesDefinition;
  protected empty(): models.TicketClassesPage { return { ticketClasses: [], pageNumber: 0, pageCount: 0 }; }

  /** List one event's ticket classes with pagination. */
  async invoke(call: Call, input: models.ListTicketClassesInput): Promise<QueryAttempt<models.TicketClassesPage>> {
    const page = pageNumber(input.page);
    if (!isId(input.eventId) || page === undefined) return this.defect();
    return this.read(call, `/events/${input.eventId}/ticket_classes/?page=${page}`, tickets, 'listed');
  }
}

/** Replace one ticket class name and verify the change. */
export class UpdateTicketClassOperation extends MutationOperation<models.UpdateTicketClassInput, models.TicketClassMetadata> {
  protected readonly operation = 'updateTicketClass';
  protected readonly contract = contracts.UpdateTicketClassDefinition;
  protected empty(): models.TicketClassMetadata { return { id: '', eventId: '', name: '', quantityTotal: 0 }; }

  /** Replace one ticket class name and verify the change. */
  async invoke(call: Call, input: models.UpdateTicketClassInput): Promise<MutationAttempt<models.TicketClassMetadata>> {
    if (!isId(input.eventId) || !isId(input.ticketClassId) || !validName(input.name)) return this.defect();
    const path = ticketPath(input.eventId, input.ticketClassId);
    const payload = { ticket_class: { name: input.name } };
    let exchange = await this.client[requestProvider](call, 'POST', path, payload);
    let decision = this.classify(exchange);
    if (decision) return decision;
    try {
      if (ticket(decodeBody(exchange.body)).id !== input.ticketClassId)
        throw new TypeError('Ticket class ID does not match');
    } catch { return this.retry('PROTOCOL', 'Eventbrite ticket class update was unconfirmed'); }
    exchange = await this.client[requestProvider](call, 'GET', path);
    decision = this.classify(exchange);
    if (decision) return decision;
    try {
      const current = ticket(decodeBody(exchange.body));
      if (current.id !== input.ticketClassId || current.name !== input.name)
        throw new TypeError('Ticket class name was not confirmed');
      return this.success(call, 'updated', current, current.id);
    } catch { return this.retry('PROTOCOL', 'Updated ticket class name is not yet confirmed'); }
  }
}

/** Create one free ticket class for an event with bounded duplicate sends. */
export class CreateTicketClassOperation extends LimitedCreate<models.CreateTicketClassInput, models.TicketClassMetadata> {
  protected readonly operation = 'createTicketClass';
  protected readonly contract = contracts.CreateTicketClassDefinition;
  protected readonly successBranch = 'created';
  protected empty(): models.TicketClassMetadata { return { id: '', eventId: '', name: '', quantityTotal: 0 }; }

  /** Create one free ticket class for an event with bounded duplicate sends. */
  async invoke(call: Call, input: models.CreateTicketClassInput): Promise<MutationAttempt<models.TicketClassMetadata>> {
    if (!isId(input.eventId) || !validName(input.name)) return this.defect();
    let quantity: Integer;
    try { quantity = lowerBound(input.quantityTotal, 1); }
    catch { return this.defect(); }
    const eventId = input.eventId;
    const payload = { ticket_class: { name: input.name, quantity_total: quantity, free: true } };
    return this.create(call, {
      path: eventPath(eventId) + 'ticket_classes/', payload,
      decode: value => {
        const created = ticket(value);
        if (created.eventId !== eventId) throw new TypeError('Ticket class event ID does not match');
        return created;
      },
      readPath: id => ticketPath(eventId, id),
      readDecode: ticket,
    });
  }
}
