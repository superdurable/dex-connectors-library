// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import {
  isObject, isValidCursor, readNextCursor,
  type ProductboardClient, type Exchange,
} from './client.js';
import {
  GetFeatureDefinition,
  CreateFeatureDefinition,
  RenameFeatureDefinition,
  DeleteFeatureDefinition,
  ListNotesDefinition,
  GetNoteDefinition,
  CreateTextNoteDefinition,
  RenameNoteDefinition,
  ArchiveNoteDefinition,
  DeleteNoteDefinition,
} from './generated/definitions.js';
import type {
  ArchiveNoteInput,
  ArchivedNote,
  CreateFeatureInput,
  CreateTextNoteInput,
  DeleteFeatureInput,
  DeleteNoteInput,
  DeletedFeature,
  DeletedNote,
  FeatureMetadata,
  GetFeatureInput,
  GetNoteInput,
  ListNotesInput,
  NoteMetadata,
  NotesPage,
  RenameFeatureInput,
  RenameNoteInput,
  RenamedNote,
} from './generated/models.js';


/** Read one Productboard feature by ID. */
export class GetFeatureOperation implements Query<GetFeatureInput, FeatureMetadata> {
  /** Bind the authenticated client. */
  constructor(private readonly client: ProductboardClient) {}

  /** Return the generated operation contract. */
  definition(): QueryDefinition { return GetFeatureDefinition; }
  /** Read one Productboard feature by ID. */
  invoke(call: Call, input: GetFeatureInput): Promise<QueryAttempt<FeatureMetadata>> {
    return getFeature(this.client, call, input);
  }
}

/** Create a feature below a Productboard component. */
export class CreateFeatureOperation implements Mutation<CreateFeatureInput, FeatureMetadata> {
  /** Bind the authenticated client. */
  constructor(private readonly client: ProductboardClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return CreateFeatureDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Create a feature below a Productboard component. */
  invoke(call: Call, input: CreateFeatureInput): Promise<MutationAttempt<FeatureMetadata>> {
    return createFeature(this.client, call, input);
  }
}

/** Replace the name of a Productboard feature. */
export class RenameFeatureOperation implements Mutation<RenameFeatureInput, FeatureMetadata> {
  /** Bind the authenticated client. */
  constructor(private readonly client: ProductboardClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return RenameFeatureDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Replace the name of a Productboard feature. */
  invoke(call: Call, input: RenameFeatureInput): Promise<MutationAttempt<FeatureMetadata>> {
    return renameFeature(this.client, call, input);
  }
}

/** Delete one Productboard feature and its subfeatures. */
export class DeleteFeatureOperation implements Mutation<DeleteFeatureInput, DeletedFeature> {
  /** Bind the authenticated client. */
  constructor(private readonly client: ProductboardClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return DeleteFeatureDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Delete one Productboard feature and its subfeatures. */
  invoke(call: Call, input: DeleteFeatureInput): Promise<MutationAttempt<DeletedFeature>> {
    return deleteFeature(this.client, call, input);
  }
}

/** List one page of Productboard note metadata. */
export class ListNotesOperation implements Query<ListNotesInput, NotesPage> {
  /** Bind the authenticated client. */
  constructor(private readonly client: ProductboardClient) {}

  /** Return the generated operation contract. */
  definition(): QueryDefinition { return ListNotesDefinition; }
  /** List one page of Productboard note metadata. */
  invoke(call: Call, input: ListNotesInput): Promise<QueryAttempt<NotesPage>> {
    return listNotes(this.client, call, input);
  }
}

/** Read one note without returning its content. */
export class GetNoteOperation implements Query<GetNoteInput, NoteMetadata> {
  /** Bind the authenticated client. */
  constructor(private readonly client: ProductboardClient) {}

  /** Return the generated operation contract. */
  definition(): QueryDefinition { return GetNoteDefinition; }
  /** Read one note without returning its content. */
  invoke(call: Call, input: GetNoteInput): Promise<QueryAttempt<NoteMetadata>> {
    return getNote(this.client, call, input);
  }
}

/** Create a Productboard text note. */
export class CreateTextNoteOperation implements Mutation<CreateTextNoteInput, NoteMetadata> {
  /** Bind the authenticated client. */
  constructor(private readonly client: ProductboardClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return CreateTextNoteDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Create a Productboard text note. */
  invoke(call: Call, input: CreateTextNoteInput): Promise<MutationAttempt<NoteMetadata>> {
    return createTextNote(this.client, call, input);
  }
}

/** Replace the title of a Productboard note. */
export class RenameNoteOperation implements Mutation<RenameNoteInput, RenamedNote> {
  /** Bind the authenticated client. */
  constructor(private readonly client: ProductboardClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return RenameNoteDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Replace the title of a Productboard note. */
  invoke(call: Call, input: RenameNoteInput): Promise<MutationAttempt<RenamedNote>> {
    return renameNote(this.client, call, input);
  }
}

/** Archive a Productboard note. */
export class ArchiveNoteOperation implements Mutation<ArchiveNoteInput, ArchivedNote> {
  /** Bind the authenticated client. */
  constructor(private readonly client: ProductboardClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return ArchiveNoteDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Archive a Productboard note. */
  invoke(call: Call, input: ArchiveNoteInput): Promise<MutationAttempt<ArchivedNote>> {
    return archiveNote(this.client, call, input);
  }
}

/** Delete one Productboard note and its relationships. */
export class DeleteNoteOperation implements Mutation<DeleteNoteInput, DeletedNote> {
  /** Bind the authenticated client. */
  constructor(private readonly client: ProductboardClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return DeleteNoteDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Delete one Productboard note and its relationships. */
  invoke(call: Call, input: DeleteNoteInput): Promise<MutationAttempt<DeletedNote>> {
    return deleteNote(this.client, call, input);
  }
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const noteTypes = new Set(['textNote', 'conversationNote', 'opportunityNote']);
const emptyFeature = (): FeatureMetadata => ({ id: '', name: '' });
const emptyNote = (): NoteMetadata => ({ id: '', type: '', name: '' });

async function getFeature(client: ProductboardClient, call: Call, input: GetFeatureInput): Promise<QueryAttempt<FeatureMetadata>> {
  const operation = 'getFeature';
  const empty = emptyFeature();
  if (!validID(input.featureId)) return queryBranch(operation, 'defect', empty, 'VALIDATION');
  const response = await client.exchange(call, 'GET', featureLookup(input.featureId));
  return read(operation, response, 'found', empty, body => readFeature(body, input.featureId), true);
}

async function getNote(client: ProductboardClient, call: Call, input: GetNoteInput): Promise<QueryAttempt<NoteMetadata>> {
  const operation = 'getNote';
  const empty = emptyNote();
  if (!validID(input.noteId)) return queryBranch(operation, 'defect', empty, 'VALIDATION');
  const response = await client.exchange(call, 'GET', noteLookup(input.noteId));
  return read(operation, response, 'found', empty, body => readNote(body, input.noteId), true);
}

async function listNotes(client: ProductboardClient, call: Call, input: ListNotesInput): Promise<QueryAttempt<NotesPage>> {
  const operation = 'listNotes';
  const empty: NotesPage = { notes: [], nextCursor: '' };
  const cursor = input.pageCursor ?? '';
  if (!isValidCursor(cursor)) return queryBranch(operation, 'defect', empty, 'VALIDATION');
  const query = new URLSearchParams({ 'fields[]': 'name' });
  if (cursor) query.set('pageCursor', cursor);
  const response = await client.exchange(call, 'GET', `/notes?${query}`);
  return read(operation, response, 'listed', empty, body => {
    const document = parseJSON(body);
    if (!isObject(document) || !Array.isArray(document.data)) return undefined;
    const notes: NoteMetadata[] = [];
    for (const value of document.data as unknown[]) {
      const note = decodeNote(value);
      if (!note) return undefined;
      notes.push(note);
    }
    const nextCursor = readNextCursor(document, client.baseURL, 'notes');
    return nextCursor === undefined ? undefined : { notes, nextCursor };
  });
}

function read<Output>(
  operation: string, response: Exchange, branch: string, empty: Output,
  decode: (body: Uint8Array) => Output | undefined, hasNotFound = false,
): QueryAttempt<Output> {
  if (response.error === 'credential') return queryBranch(operation, 'defect', empty, 'AUTHENTICATION');
  if (response.status === 404 && hasNotFound) return queryBranch(operation, 'notFound', empty, 'NOT_FOUND');
  const kind = retryKind(response);
  if (kind) return newQueryRetry(failure(operation, kind), response.retryAfterMs);
  if (response.status !== 200) return queryBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION');
  const output = response.error ? undefined : decode(response.body);
  return output ? newQueryBranch(branch, output) : queryBranch(operation, 'invalidResponse', empty, 'PROTOCOL');
}

async function renameFeature(client: ProductboardClient, call: Call, input: RenameFeatureInput): Promise<MutationAttempt<FeatureMetadata>> {
  const operation = 'renameFeature';
  const empty = emptyFeature();
  if (!validID(input.featureId) || !validName(input.name)) return mutationBranch(operation, 'defect', empty, 'VALIDATION');
  const response = await client.exchange(call, 'PATCH', '/entities/' + input.featureId, fields({ name: input.name }));
  return repeatable(operation, response, 'renamed', empty, { id: input.featureId, name: input.name }, 200, 'feature');
}

async function renameNote(client: ProductboardClient, call: Call, input: RenameNoteInput): Promise<MutationAttempt<RenamedNote>> {
  const operation = 'renameNote';
  const empty = { id: '', name: '' };
  if (!validID(input.noteId) || !validName(input.name)) return mutationBranch(operation, 'defect', empty, 'VALIDATION');
  const response = await client.exchange(call, 'PATCH', '/notes/' + input.noteId, fields({ name: input.name }));
  return repeatable(operation, response, 'renamed', empty, { id: input.noteId, name: input.name });
}

async function archiveNote(client: ProductboardClient, call: Call, input: ArchiveNoteInput): Promise<MutationAttempt<ArchivedNote>> {
  const operation = 'archiveNote';
  const empty = { id: '' };
  if (!validID(input.noteId)) return mutationBranch(operation, 'defect', empty, 'VALIDATION');
  const response = await client.exchange(call, 'PATCH', '/notes/' + input.noteId, fields({ archived: true }));
  return repeatable(operation, response, 'archived', empty, { id: input.noteId });
}

async function deleteFeature(client: ProductboardClient, call: Call, input: DeleteFeatureInput): Promise<MutationAttempt<DeletedFeature>> {
  return deleteResource(client, call, 'deleteFeature', '/entities/', input.featureId);
}

async function deleteNote(client: ProductboardClient, call: Call, input: DeleteNoteInput): Promise<MutationAttempt<DeletedNote>> {
  return deleteResource(client, call, 'deleteNote', '/notes/', input.noteId);
}

async function deleteResource(
  client: ProductboardClient, call: Call, operation: string, path: string, id: string,
): Promise<MutationAttempt<{ id: string }>> {
  const empty = { id: '' };
  if (!validID(id)) return mutationBranch(operation, 'defect', empty, 'VALIDATION');
  const response = await client.exchange(call, 'DELETE', path + id);
  return repeatable(operation, response, 'deleted', empty, { id }, 204);
}

function repeatable<Output extends { id: string }>(
  operation: string, response: Exchange, branch: string, empty: Output, output: Output,
  status = 200, expectedType = '',
): MutationAttempt<Output> {
  if (response.error === 'credential') return mutationBranch(operation, 'defect', empty, 'AUTHENTICATION');
  if (response.status === 404 && definiteRefusal(response)) return mutationBranch(operation, 'notFound', empty, 'NOT_FOUND');
  const kind = retryKind(response);
  if (kind) return retry(operation, kind, response.retryAfterMs);
  if (response.status !== status) {
    if (definiteRefusal(response)) return mutationBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION');
    return retry(operation, 'TRANSPORT');
  }
  if (status === 200) {
    if (response.error || createdID(response.body, expectedType) !== output.id) return retry(operation, 'PROTOCOL');
  } else if (response.error) return retry(operation, 'TRANSPORT');
  return newMutationBranch(branch, output);
}

async function createFeature(client: ProductboardClient, call: Call, input: CreateFeatureInput): Promise<MutationAttempt<FeatureMetadata>> {
  if (!validID(input.parentComponentId) || !validName(input.name)) {
    return mutationBranch('createFeature', 'defect', emptyFeature(), 'VALIDATION');
  }
  const payload = { data: {
    type: 'feature',
    fields: { name: input.name },
    relationships: [{ type: 'parent', target: { type: 'component', id: input.parentComponentId } }],
  } };
  return create(client, call, CreateFeatureDefinition, '/entities', payload, emptyFeature(), input.name,
    id => ({ id, name: input.name }), featureLookup, readFeature, 'feature');
}

async function createTextNote(client: ProductboardClient, call: Call, input: CreateTextNoteInput): Promise<MutationAttempt<NoteMetadata>> {
  if (!validName(input.name) || !input.content || Buffer.byteLength(input.content) > 100_000 || /\p{Surrogate}/u.test(input.content)) {
    return mutationBranch('createTextNote', 'defect', emptyNote(), 'VALIDATION');
  }
  const payload = { data: { type: 'textNote', fields: { name: input.name, content: input.content } } };
  return create(client, call, CreateTextNoteDefinition, '/notes', payload, emptyNote(), input.name,
    id => ({ id, name: input.name, type: 'textNote' }), noteLookup, readNote);
}

async function create<Output extends FeatureMetadata | NoteMetadata>(
  client: ProductboardClient, call: Call, definition: MutationDefinition, path: string, payload: object,
  empty: Output, name: string, makeOutput: (id: string) => Output, lookup: (id: string) => string,
  decode: (body: Uint8Array, id: string) => Output | undefined, expectedType = '',
): Promise<MutationAttempt<Output>> {
  const operation = definition.operation.operationId;
  const maxSends = definitionMaxSends(definition);
  let fence: Fence;
  try {
    fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs!, { maxSends });
  } catch {
    return mutationBranch(operation, 'defect', empty, 'LOCAL_DEFECT');
  }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return retry(operation, 'AVAILABILITY');
  const priorSends = decision.priorSendUpperBound ?? 0;
  const effectiveCap = maxSends >= 2 ? call.maxSendsOverride ?? maxSends : 1;
  const providerId = decision.marker?.providerId;
  if (providerId) {
    const response = await client.exchange(call, 'GET', lookup(providerId));
    const output = response.status === 200 && !response.error ? decode(response.body, providerId) : undefined;
    if (output?.name === name) return newMutationBranch('created', output);
    return priorSends >= effectiveCap ? uncertain(operation, empty) : retry(operation, 'AVAILABILITY');
  }
  if (decision.kind === 'readBackRequired') return uncertain(operation, empty);
  const atCap = priorSends + 1 >= effectiveCap;
  const request = await client.prepareRequest(call, 'POST', path, payload);
  if (!request) {
    if (priorSends) return unknownOutcome(operation, empty, atCap);
    return mutationBranch(operation, 'defect', empty, 'AUTHENTICATION');
  }
  let response: Exchange;
  try {
    response = await fence.dispatch(signal => client.dispatch(request, signal));
  } catch {
    return retry(operation, 'TRANSPORT');
  }
  return classifyCreate(operation, fence, response, empty, makeOutput, priorSends, atCap, expectedType);
}

async function classifyCreate<Output>(
  operation: string, fence: Fence, response: Exchange, empty: Output, makeOutput: (id: string) => Output,
  priorSends: number, atCap: boolean, expectedType: string,
): Promise<MutationAttempt<Output>> {
  if (response.error === 'request') {
    if (response.isNotSent) await recordCanResend(fence);
    return retry(operation, 'TRANSPORT');
  }
  if (response.status === 429 || response.status === 503) {
    if (!await recordCanResend(fence)) return retry(operation, 'AVAILABILITY');
    return retry(operation, response.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', response.retryAfterMs);
  }
  if (response.status !== 201) {
    if (response.error || !definiteRefusal(response)) return unknownOutcome(operation, empty, atCap);
    if (!await recordCanResend(fence)) return retry(operation, 'AVAILABILITY');
    if (priorSends) return unknownOutcome(operation, empty, atCap);
    return mutationBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION');
  }
  const id = response.error ? undefined : createdID(response.body, expectedType);
  if (!id) return unknownOutcome(operation, empty, atCap);
  try {
    await fence.recordProviderId(id);
  } catch {
    return retry(operation, 'AVAILABILITY');
  }
  return newMutationBranch('created', makeOutput(id));
}

async function recordCanResend(fence: Fence): Promise<boolean> {
  try {
    await fence.recordCanResend();
    return true;
  } catch {
    return false;
  }
}

function definiteRefusal(response: Exchange): boolean {
  if (!refusalStatuses.has(response.status)) return false;
  const doc = parseJSON(response.body);
  return isObject(doc) && typeof doc.message === 'string' && Boolean(doc.message);
}

function readFeature(body: Uint8Array, id: string): FeatureMetadata | undefined {
  const data = entity(body);
  if (data?.id !== id || data.type !== 'feature' || !isObject(data.fields) ||
      typeof data.fields.name !== 'string' || !data.fields.name) return undefined;
  return { id, name: data.fields.name };
}

function readNote(body: Uint8Array, id: string): NoteMetadata | undefined {
  const note = decodeNote(entity(body));
  return note?.id === id ? note : undefined;
}

function decodeNote(note: unknown): NoteMetadata | undefined {
  if (!isObject(note) || !validID(note.id) || typeof note.type !== 'string' || !noteTypes.has(note.type) ||
      !isObject(note.fields) || typeof note.fields.name !== 'string' || !note.fields.name.trim()) return undefined;
  return { id: note.id, type: note.type, name: note.fields.name };
}

function createdID(body: Uint8Array, expectedType: string): string | undefined {
  const data = entity(body);
  return data && validID(data.id) && (!expectedType || data.type === expectedType) ? data.id : undefined;
}

function entity(body: Uint8Array): Record<string, unknown> | undefined {
  const doc = parseJSON(body);
  return isObject(doc) && isObject(doc.data) ? doc.data : undefined;
}

function parseJSON(body: Uint8Array): unknown {
  try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; }
}

function featureLookup(id: string): string {
  return `/entities/${id}?fields%5B%5D=name`;
}

function noteLookup(id: string): string {
  return `/notes/${id}?fields=name`;
}

function fields(values: Record<string, string | boolean>): object {
  return { data: { fields: values } };
}

function validID(value: unknown): value is string {
  return typeof value === 'string' && /^[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}$/.test(value);
}

function validName(name: string): boolean {
  return isValidCursor(name) && Boolean(name.trim()) && Buffer.byteLength(name) <= 500;
}

function retryKind(response: Exchange): Failure['kind'] | undefined {
  if (response.status === 429) return 'RATE_LIMIT';
  if (response.status === 408 || response.status >= 500) return 'AVAILABILITY';
  if (response.error && response.status === 0) return 'TRANSPORT';
  return undefined;
}

function failure(operation: string, kind: Failure['kind']): Failure {
  return { provider: 'productboard', operation, kind, message: `Productboard ${operation}: ${kind.toLowerCase().replaceAll('_', ' ')}` };
}

function queryBranch<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind']): QueryAttempt<Output> {
  return newQueryBranch(branch, empty, {}, failure(operation, kind));
}

function mutationBranch<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind']): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, {}, failure(operation, kind));
}

function retry<Output>(operation: string, kind: Failure['kind'], delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind), delay);
}

function uncertain<Output>(operation: string, empty: Output): MutationAttempt<Output> {
  return newMutationUncertain(empty, failure(operation, 'TRANSPORT'));
}

function unknownOutcome<Output>(operation: string, empty: Output, atCap: boolean): MutationAttempt<Output> {
  return atCap ? uncertain(operation, empty) : retry(operation, 'TRANSPORT');
}
