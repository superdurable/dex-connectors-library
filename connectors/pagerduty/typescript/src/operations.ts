// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry, type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type Query, type QueryAttempt } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, isHeaderSafeCredential, ProviderTransportError, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import type { PagerDutyClient, ExchangeFailure } from './client.js';
import { GetIncidentDefinition, ListIncidentsDefinition, ListIncidentNotesDefinition, ListLogEntriesDefinition, GetLogEntryDefinition, GetUserDefinition, UpdateIncidentDefinition, CreateIncidentDefinition, CreateIncidentNoteDefinition } from './generated/definitions.js';
import type { GetIncidentInput, Incident, IncidentPage, ListIncidentsInput, CreateIncidentInput, CreateIncidentNoteInput, GetLogEntryInput, GetUserInput, IncidentNote, IncidentNotes, ListIncidentNotesInput, ListLogEntriesInput, LogEntry, LogEntryPage, UpdateIncidentInput, User } from './generated/models.js';

const emptyIncident: Incident = { id: '', title: '', status: '' };
const emptyPage: IncidentPage = { incidents: [], limit: 0, offset: 0, more: false };

/** List one bounded page of PagerDuty incidents. */
export class ListIncidentsOperation implements Query<ListIncidentsInput, IncidentPage> {
  /** Bind a provider client. */ constructor(private readonly client: PagerDutyClient) {}
  /** Return the manifest definition. */ definition() { return ListIncidentsDefinition; }
  /** Validate and classify one list attempt. */
  async invoke(call: Call, input: ListIncidentsInput): Promise<QueryAttempt<IncidentPage>> {
    const limit = input.limit || 25;
    const offset = input.offset ?? 0;
    if (!Number.isInteger(limit) || limit < 1 || limit > 100 || !Number.isInteger(offset) || offset < 0) return failed('listIncidents', 'defect', 'VALIDATION', 'limit must be 1–100 and offset nonnegative', emptyPage);
    const result = await this.client.exchange(call, 'listIncidents', `/incidents?limit=${limit}&offset=${offset}`, false);
    if ('outcome' in result) return classify(result.outcome, emptyPage);
    try {
      const document = JSON.parse(Buffer.from(result.response.body).toString('utf8')) as Record<string, unknown>;
      if (!document || typeof document !== 'object' || !Array.isArray(document.incidents)) throw new TypeError('incidents missing');
      const incidents = document.incidents.map(decodeIncident);
      return newQueryBranch('listed', { incidents, limit: goInteger(document.limit), offset: goInteger(document.offset), more: goBoolean(document.more) }, {});
    } catch { return failed('listIncidents', 'invalidResponse', 'PROTOCOL', 'provider response is incomplete or malformed', emptyPage); }
  }
}

/** Look up one PagerDuty incident. */
export class GetIncidentOperation implements Query<GetIncidentInput, Incident> {
  /** Bind a provider client. */ constructor(private readonly client: PagerDutyClient) {}
  /** Return the manifest definition. */ definition() { return GetIncidentDefinition; }
  /** Validate and classify one lookup attempt. */
  async invoke(call: Call, input: GetIncidentInput): Promise<QueryAttempt<Incident>> {
    if (!input.id.trim()) return failed('getIncident', 'defect', 'VALIDATION', 'incident ID is required', emptyIncident);
    const result = await this.client.exchange(call, 'getIncident', `/incidents/${goPathEscape(input.id)}`, true);
    if ('outcome' in result) return classify(result.outcome, emptyIncident);
    try {
      const document = JSON.parse(Buffer.from(result.response.body).toString('utf8')) as Record<string, unknown>;
      const incident = decodeIncident(document.incident);
      if (!incident.id) throw new TypeError('incident missing');
      return newQueryBranch('found', incident, {});
    } catch { return failed('getIncident', 'invalidResponse', 'PROTOCOL', 'provider response is incomplete or malformed', emptyIncident); }
  }
}

const emptyNote: IncidentNote = { id: '', content: '', created_at: '' };
const emptyNotes: IncidentNotes = { notes: [] };
const emptyLog: LogEntry = { id: '', type: '', summary: '' };
const emptyLogPage: LogEntryPage = { log_entries: [], limit: 0, offset: 0, more: false };
const emptyUser: User = { id: '', name: '', email: '' };

type Document = Record<string, unknown>;

/** List all notes on one incident. */
export class ListIncidentNotesOperation implements Query<ListIncidentNotesInput, IncidentNotes> {
  /** Bind the provider client. */ constructor(private readonly client: PagerDutyClient) {}
  /** Return the manifest contract. */ definition() { return ListIncidentNotesDefinition; }
  /** Validate the incident ID and read its notes in provider order. */
  async invoke(call: Call, input: ListIncidentNotesInput): Promise<QueryAttempt<IncidentNotes>> {
    const operation = 'listIncidentNotes';
    if (!input.incidentId.trim()) return failed(operation, 'defect', 'VALIDATION', 'incident ID is required', emptyNotes);
    const path = `/incidents/${goPathEscape(input.incidentId)}/notes`;
    return query(this.client, call, operation, path, 'listed', emptyNotes, true, document => ({
      notes: entries(document, 'notes').map(decodeNote),
    }));
  }
}

/** Read one page of account audit log entries. */
export class ListLogEntriesOperation implements Query<ListLogEntriesInput, LogEntryPage> {
  /** Bind the provider client. */ constructor(private readonly client: PagerDutyClient) {}
  /** Return the manifest contract. */ definition() { return ListLogEntriesDefinition; }
  /** Apply paging defaults, then read up to the requested limit. */
  async invoke(call: Call, input: ListLogEntriesInput): Promise<QueryAttempt<LogEntryPage>> {
    const operation = 'listLogEntries';
    const limit = input.limit || 25, offset = input.offset ?? 0;
    if (!Number.isSafeInteger(limit) || limit < 1 || limit > 100 || !Number.isSafeInteger(offset) || offset < 0)
      return failed(operation, 'defect', 'VALIDATION', 'limit must be 1–100 and offset nonnegative', emptyLogPage);
    return query(this.client, call, operation, `/log_entries?limit=${limit}&offset=${offset}`, 'listed', emptyLogPage, false, document => ({
      log_entries: entries(document, 'log_entries').map(decodeLog),
      limit: goInteger(field(document, 'limit')), offset: goInteger(field(document, 'offset')), more: goBoolean(field(document, 'more')),
    }));
  }
}

/** Read a PagerDuty audit log entry by ID. */
export class GetLogEntryOperation implements Query<GetLogEntryInput, LogEntry> {
  /** Bind the provider client. */ constructor(private readonly client: PagerDutyClient) {}
  /** Return the manifest contract. */ definition() { return GetLogEntryDefinition; }
  /** Validate and retrieve the requested entry. */
  async invoke(call: Call, input: GetLogEntryInput): Promise<QueryAttempt<LogEntry>> {
    const operation = 'getLogEntry';
    if (!input.id.trim()) return failed(operation, 'defect', 'VALIDATION', 'log entry ID is required', emptyLog);
    return query(this.client, call, operation, `/log_entries/${goPathEscape(input.id)}`, 'found', emptyLog, true,
      document => decodeLog(requiredObject(document, 'log_entry')));
  }
}

/** Read selected fields of a PagerDuty profile. */
export class GetUserOperation implements Query<GetUserInput, User> {
  /** Bind the provider client. */ constructor(private readonly client: PagerDutyClient) {}
  /** Return the manifest contract. */ definition() { return GetUserDefinition; }
  /** Validate and retrieve the requested profile. */
  async invoke(call: Call, input: GetUserInput): Promise<QueryAttempt<User>> {
    const operation = 'getUser';
    if (!input.id.trim()) return failed(operation, 'defect', 'VALIDATION', 'user ID is required', emptyUser);
    return query(this.client, call, operation, `/users/${goPathEscape(input.id)}`, 'found', emptyUser, true, document => {
      const user = requiredObject(document, 'user');
      return { id: goString(field(user, 'id')), name: goString(field(user, 'name')), email: goString(field(user, 'email')) };
    });
  }
}

/** Set an incident's absolute status. */
export class UpdateIncidentOperation implements Mutation<UpdateIncidentInput, Incident> {
  /** Bind the provider client. */ constructor(private readonly client: PagerDutyClient) {}
  /** Return the safely retryable update contract. */ definition() { return UpdateIncidentDefinition; }
  /** Use the stable Dex call ID when recording this write. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate the actor and use a replay-safe PUT. */
  async invoke(call: Call, input: UpdateIncidentInput): Promise<MutationAttempt<Incident>> {
    const operation = 'updateIncident';
    if (!input.id.trim() || !validActor(input.fromUserEmail) || !['acknowledged', 'resolved'].includes(input.status))
      return mutationFailed(operation, 'defect', 'VALIDATION', 'incident ID, acknowledged or resolved status, and actor email are required', emptyIncident);
    let token: string;
    try { token = await this.client.resolveToken(call); }
    catch { return mutationFailed(operation, 'defect', 'AUTHENTICATION', 'connection credentials or request are invalid', emptyIncident); }
    const path = `/incidents/${goPathEscape(input.id)}`;
    const body = { incident: { type: 'incident_reference', status: input.status } };
    let response: WriteResponse;
    try { response = await writeRequest(this.client, token, 'PUT', path, call.context.cancellationSignal, body, input.fromUserEmail); }
    catch { return mutationRetry(operation, 'AVAILABILITY', 'provider request failed'); }
    const { status, document, tooLarge, retryAfterMs } = response;
    if (status === 429) return mutationRetry(operation, 'RATE_LIMIT', 'provider rate limited the request', retryAfterMs);
    if (status === 408 || status >= 500) return mutationRetry(operation, 'AVAILABILITY', 'provider is temporarily unavailable', retryAfterMs);
    if (![200, 201, 202].includes(status)) {
      if (!definiteRefusal(status, document)) return mutationRetry(operation, 'TRANSPORT', 'provider write outcome is unknown');
      if (status === 404) return mutationFailed(operation, 'notFound', 'NOT_FOUND', 'provider resource was not found', emptyIncident);
      return mutationFailed(operation, 'providerRejected', 'PROVIDER_REJECTION', `provider rejected the request with HTTP ${status}`, emptyIncident);
    }
    if (tooLarge) return mutationRetry(operation, 'RESPONSE_TOO_LARGE', 'provider response exceeded the configured limit');
    if (!document) return mutationRetry(operation, 'AVAILABILITY', 'provider response was interrupted');
    if (field(document, 'error') != null) return mutationRetry(operation, 'PROTOCOL', 'provider returned a contradictory write response');
    try { return newMutationBranch('updated', decodeIncident(requiredObject(document, 'incident')), {}); }
    catch { return mutationRetry(operation, 'PROTOCOL', 'provider response is incomplete or malformed'); }
  }
}

/** Create an incident using a stable key and bounded sends. */
export class CreateIncidentOperation implements Mutation<CreateIncidentInput, Incident> {
  /** Bind the provider client. */ constructor(private readonly client: PagerDutyClient) {}
  /** Return the limited-send creation contract. */ definition() { return CreateIncidentDefinition; }
  /** Derive the PagerDuty incident key from the stable Dex call ID. */ idempotencyKey(callId: string): string { return callId; }

  /** Read back earlier possible sends by incident key before resending. */
  async invoke(call: Call, input: CreateIncidentInput): Promise<MutationAttempt<Incident>> {
    const operation = 'createIncident';
    if (!input.serviceId.trim() || !input.title.trim() || !validActor(input.fromUserEmail))
      return mutationFailed(operation, 'defect', 'VALIDATION', 'service ID, title, and actor email are required', emptyIncident);
    const key = call.idempotencyKey ?? call.id;
    const body = { incident: {
      type: 'incident', title: input.title, service: { id: input.serviceId, type: 'service_reference' }, incident_key: key,
    } };
    return limitedCreate(this.client, call, this.definition(), {
      operation, path: '/incidents', body, actor: input.fromUserEmail, empty: emptyIncident,
      decode: document => decodeIncident(requiredObject(document, 'incident')),
      readBack: () => this.readBack(call, key, input.serviceId),
    });
  }

  private async readBack(call: Call, key: string, serviceId: string): Promise<Incident | undefined> {
    const parameters = new URLSearchParams({ incident_key: key, 'service_ids[]': serviceId });
    try {
      const token = await this.client.resolveToken(call);
      const response = await this.client.request(token, 'GET', `/incidents?${parameters}`, call.context.cancellationSignal);
      if (response.status !== 200) return undefined;
      const incidents = entries(parseDocument(response), 'incidents').map(entry => ({
        incident: decodeIncident(entry), key: goString(field(entry, 'incident_key')),
      }));
      return incidents.find(value => value.incident.id && value.key === key)?.incident;
    } catch { return undefined; }
  }
}

/** Attach a note to an incident using a bounded number of possible sends. */
export class CreateIncidentNoteOperation implements Mutation<CreateIncidentNoteInput, IncidentNote> {
  /** Bind the provider client. */ constructor(private readonly client: PagerDutyClient) {}
  /** Return the note creation contract. */ definition() { return CreateIncidentNoteDefinition; }
  /** Use the stable Dex call ID to track local send attempts. */ idempotencyKey(callId: string): string { return callId; }

  /** Validate the note and classify one creation attempt. */
  async invoke(call: Call, input: CreateIncidentNoteInput): Promise<MutationAttempt<IncidentNote>> {
    const operation = 'createIncidentNote';
    if (!input.incidentId.trim() || !input.content.trim() || !validActor(input.fromUserEmail))
      return mutationFailed(operation, 'defect', 'VALIDATION', 'incident ID, note content, and actor email are required', emptyNote);
    return limitedCreate(this.client, call, this.definition(), {
      operation, path: `/incidents/${goPathEscape(input.incidentId)}/notes`, body: { note: { content: input.content } },
      actor: input.fromUserEmail, empty: emptyNote, decode: document => decodeNote(requiredObject(document, 'note')),
      hasNotFoundBranch: true,
    });
  }
}

async function query<Output>(client: PagerDutyClient, call: Call, operation: string, path: string, branch: string, empty: Output,
  hasNotFoundBranch: boolean, decode: (document: Document) => Output): Promise<QueryAttempt<Output>> {
  const result = await client.exchange(call, operation, path, hasNotFoundBranch);
  if ('outcome' in result) return classify(result.outcome, empty);
  try { return newQueryBranch(branch, decode(parseDocument(result.response)), {}); }
  catch { return failed(operation, 'invalidResponse', 'PROTOCOL', 'provider response is incomplete or malformed', empty); }
}

interface Creation<Output> {
  operation: string;
  path: string;
  body: object;
  actor: string;
  empty: Output;
  decode: (document: Document) => Output;
  hasNotFoundBranch?: boolean;
  readBack?: () => Promise<Output | undefined>;
}

async function limitedCreate<Output>(client: PagerDutyClient, call: Call, definition: MutationDefinition, creation: Creation<Output>): Promise<MutationAttempt<Output>> {
  const { operation, path, body, actor, empty, decode, readBack } = creation;
  const maxSends = call.maxSendsOverride ?? definitionMaxSends(definition);
  let fence: Fence;
  try { fence = newFence(call, 30_000, { maxSends }); }
  catch { return mutationFailed(operation, 'defect', 'LOCAL_DEFECT', 'dispatch fence could not be constructed', empty); }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return mutationRetry(operation, 'AVAILABILITY', 'dispatch checkpoint is unreadable');
  if (decision.kind === 'readBackRequired' || decision.kind === 'readBackThenResendAllowed') {
    const value = await readBack?.();
    if (value !== undefined) return newMutationBranch('created', value, {});
    if (decision.kind === 'readBackRequired') return unknownCreate(operation, empty, false);
  }
  const prior = decision.priorSendUpperBound ?? 0;
  let token: string;
  try { token = await client.resolveToken(call); }
  catch {
    if (prior) return mutationRetry(operation, 'AUTHENTICATION', 'credentials are unavailable for read-back or resend');
    try { await fence.recordNotSent(); }
    catch { return mutationRetry(operation, 'AVAILABILITY', 'no-send checkpoint failed'); }
    return mutationFailed(operation, 'defect', 'AUTHENTICATION', 'connection credentials are invalid', empty);
  }
  const canRetry = prior + 1 < maxSends || readBack !== undefined;
  let response: WriteResponse;
  try { response = await fence.dispatch(signal => writeRequest(client, token, 'POST', path, signal, body, actor)); }
  catch (error) {
    if (error instanceof CheckpointError || error instanceof InsufficientTimeError || error instanceof DispatchNotAllowedError ||
        error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError))
      return mutationRetry(operation, 'AVAILABILITY', 'request was not sent before the dispatch checkpoint');
    return unknownCreate(operation, empty, canRetry);
  }
  const { status, document, retryAfterMs } = response;
  if (status === 429 || status === 503) {
    try { await fence.recordCanResend(); }
    catch { return mutationRetry(operation, 'AVAILABILITY', 'retry checkpoint failed'); }
    return mutationRetry(operation, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'provider asked to retry the request', retryAfterMs);
  }
  if (status === 408 || status >= 500) return unknownCreate(operation, empty, canRetry);
  if (status < 200 || status >= 300) {
    if (prior || !definiteRefusal(status, document)) return unknownCreate(operation, empty, canRetry);
    try { await fence.recordCanResend(); }
    catch { return mutationRetry(operation, 'AVAILABILITY', 'refusal checkpoint failed'); }
    if (status === 404 && creation.hasNotFoundBranch)
      return mutationFailed(operation, 'notFound', 'NOT_FOUND', 'incident was not found', empty);
    return mutationFailed(operation, 'providerRejected', 'PROVIDER_REJECTION', 'provider rejected the creation', empty);
  }
  try { return document ? newMutationBranch('created', decode(document), {}) : unknownCreate(operation, empty, canRetry); }
  catch { return unknownCreate(operation, empty, canRetry); }
}

interface WriteResponse { status: number; retryAfterMs: number; document?: Document; tooLarge?: boolean }

async function writeRequest(client: PagerDutyClient, token: string, method: 'POST' | 'PUT', path: string,
  signal: AbortSignal | undefined, body: object, actor: string): Promise<WriteResponse> {
  let response: ProviderResponse;
  try { response = await client.request(token, method, path, signal, body, actor); }
  catch (error) {
    if ((error instanceof BodyTooLargeError || error instanceof ProviderTransportError) && error.status !== undefined)
      return { status: error.status, retryAfterMs: client.retryAfter({ headers: error.headers ?? {} }), tooLarge: error instanceof BodyTooLargeError };
    throw error;
  }
  let document: Document;
  try { document = parseDocument(response); }
  catch { document = {}; }
  return { status: response.status, retryAfterMs: client.retryAfter(response), document };
}

function mutationRetry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
  return newMutationRetry({ provider: 'pagerduty', operation, kind, message }, delay);
}

function mutationFailed<Output>(operation: string, branch: string, kind: Failure['kind'], message: string, empty: Output): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, {}, { provider: 'pagerduty', operation, kind, message });
}

function unknownCreate<Output>(operation: string, empty: Output, canRetry: boolean): MutationAttempt<Output> {
  if (canRetry) return mutationRetry(operation, 'TRANSPORT', 'provider write outcome is unknown');
  return newMutationUncertain(empty, { provider: 'pagerduty', operation, kind: 'TRANSPORT', message: 'provider write may have succeeded' });
}

function definiteRefusal(status: number, document: Document | undefined): boolean {
  if (!document || ![400, 401, 403, 404, 411, 413, 414, 415, 422].includes(status)) return false;
  if (Object.keys(document).some(key => ['incident', 'note'].includes(key.toLowerCase()))) return false;
  const error = field(document, 'error');
  const message = isDocument(error) ? field(error, 'message') : undefined;
  return typeof message === 'string' && !!message.trim();
}

function validActor(value: string): boolean {
  return isHeaderSafeCredential(value) && /^[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*@(?:[^\s@.<>()[\],;:"]+\.)*[^\s@.<>()[\],;:"]+$/u.exec(value)?.[0] === value;
}

function parseDocument(response: ProviderResponse): Document {
  const document: unknown = JSON.parse(Buffer.from(response.body).toString('utf8'));
  if (!isDocument(document)) throw new TypeError('provider returned a non-object');
  return document;
}

function isDocument(value: unknown): value is Document {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function field(document: Document, name: string): unknown {
  if (Object.hasOwn(document, name)) return document[name];
  const key = Object.keys(document).find(key => key.toLowerCase() === name.toLowerCase());
  return key === undefined ? undefined : document[key];
}

function entries(document: Document, name: string): Document[] {
  const value = field(document, name);
  if (!Array.isArray(value)) throw new TypeError('provider omitted the result list');
  return value.map((entry: unknown) => {
    if (entry === null) return {};
    if (!isDocument(entry)) throw new TypeError('provider returned an invalid list item');
    return entry;
  });
}

function requiredObject(document: Document, name: string): Document {
  const entry = field(document, name);
  if (!isDocument(entry) || !goString(field(entry, 'id'))) throw new TypeError('provider omitted the resource ID');
  return entry;
}

function decodeNote(document: Document): IncidentNote {
  return { id: goString(field(document, 'id')), content: goString(field(document, 'content')), created_at: goString(field(document, 'created_at')) };
}

function decodeLog(document: Document): LogEntry {
  return { id: goString(field(document, 'id')), type: goString(field(document, 'type')), summary: goString(field(document, 'summary')) };
}

function classify<Output>(outcome: ExchangeFailure, empty: Output): QueryAttempt<Output> {
  if (outcome.disposition === 'retry') return newQueryRetry(outcome.failure, outcome.retryAfterMs);
  return newQueryBranch(outcome.disposition, empty, {}, outcome.failure);
}
function failed<Output>(operation: string, branch: string, kind: Failure['kind'], message: string, empty: Output): QueryAttempt<Output> {
  return newQueryBranch(branch, empty, {}, { kind, provider: 'pagerduty', operation, message });
}
function decodeIncident(value: unknown): Incident {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('incident invalid');
  const entry = value as Record<string, unknown>;
  return { id: goString(entry.id), title: goString(entry.title), status: goString(entry.status) };
}
function goString(value: unknown): string { if (value == null) return ''; if (typeof value !== 'string') throw new TypeError('string expected'); return value; }
function goInteger(value: unknown): number { if (value == null) return 0; if (typeof value !== 'number' || !Number.isSafeInteger(value)) throw new TypeError('integer expected'); return value; }
function goBoolean(value: unknown): boolean { if (value == null) return false; if (typeof value !== 'boolean') throw new TypeError('boolean expected'); return value; }
function goPathEscape(value: string): string { return encodeURIComponent(value).replace(/[!'()*]/g, character => `%${character.charCodeAt(0).toString(16).toUpperCase()}`).replaceAll('%3A', ':').replaceAll('%40', '@').replaceAll('%26', '&').replaceAll('%3D', '=').replaceAll('%2B', '+').replaceAll('%24', '$'); }
