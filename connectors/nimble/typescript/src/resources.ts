// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { parseRetryAfter } from '@superdurable/connectors-sdk/providerhttp';
import { CheckpointError, InsufficientTimeError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import {
  contactMetadata, decodeContact, decodeContactIDsPage, emptyContact, emptyPage, failure, headerValue, invalid,
  isContactID, isObject, parseJSON, readPage, terminal, type NimbleClient, type NimbleResponse,
} from './client.js';
import {
  SearchContactIDsDefinition,
  CreateContactDefinition,
  UpdateContactDefinition,
  DeleteContactDefinition,
  ListContactNotesDefinition,
  GetContactNoteDefinition,
  CreateContactNoteDefinition,
  UpdateContactNoteDefinition,
  DeleteContactNoteDefinition,
} from './generated/definitions.js';
import type {
  ContactIDsPage,
  ContactMetadata,
  ContactNote,
  ContactNotesPage,
  CreateContactInput,
  CreateContactNoteInput,
  DeleteContactInput,
  DeleteContactNoteInput,
  DeletedContact,
  DeletedContactNote,
  GetContactNoteInput,
  ListContactNotesInput,
  SearchContactIDsInput,
  UpdateContactInput,
  UpdateContactNoteInput,
} from './generated/models.js';


/** Search one page of Nimble contact IDs. */
export class SearchContactIDsOperation implements Query<SearchContactIDsInput, ContactIDsPage> {
  /** Bind the authenticated client. */
  constructor(private readonly client: NimbleClient) {}

  /** Return the generated operation contract. */
  definition(): QueryDefinition { return SearchContactIDsDefinition; }
  /** Search one page of Nimble contact IDs. */
  invoke(call: Call, input: SearchContactIDsInput): Promise<QueryAttempt<ContactIDsPage>> {
    return searchContactIDs(this.client, call, input);
  }
}

/** Create a person contact in Nimble. */
export class CreateContactOperation implements Mutation<CreateContactInput, ContactMetadata> {
  /** Bind the authenticated client. */
  constructor(private readonly client: NimbleClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return CreateContactDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Create a person contact in Nimble. */
  invoke(call: Call, input: CreateContactInput): Promise<MutationAttempt<ContactMetadata>> {
    return createContact(this.client, call, input);
  }
}

/** Replace the fields of a Nimble contact. */
export class UpdateContactOperation implements Mutation<UpdateContactInput, ContactMetadata> {
  /** Bind the authenticated client. */
  constructor(private readonly client: NimbleClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return UpdateContactDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Replace the fields of a Nimble contact. */
  invoke(call: Call, input: UpdateContactInput): Promise<MutationAttempt<ContactMetadata>> {
    return updateContact(this.client, call, input);
  }
}

/** Delete a contact without the force option. */
export class DeleteContactOperation implements Mutation<DeleteContactInput, DeletedContact> {
  /** Bind the authenticated client. */
  constructor(private readonly client: NimbleClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return DeleteContactDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Delete a contact without the force option. */
  invoke(call: Call, input: DeleteContactInput): Promise<MutationAttempt<DeletedContact>> {
    return deleteContact(this.client, call, input);
  }
}

/** List one page of notes attached to a contact. */
export class ListContactNotesOperation implements Query<ListContactNotesInput, ContactNotesPage> {
  /** Bind the authenticated client. */
  constructor(private readonly client: NimbleClient) {}

  /** Return the generated operation contract. */
  definition(): QueryDefinition { return ListContactNotesDefinition; }
  /** List one page of notes attached to a contact. */
  invoke(call: Call, input: ListContactNotesInput): Promise<QueryAttempt<ContactNotesPage>> {
    return listContactNotes(this.client, call, input);
  }
}

/** Read one Nimble contact note. */
export class GetContactNoteOperation implements Query<GetContactNoteInput, ContactNote> {
  /** Bind the authenticated client. */
  constructor(private readonly client: NimbleClient) {}

  /** Return the generated operation contract. */
  definition(): QueryDefinition { return GetContactNoteDefinition; }
  /** Read one Nimble contact note. */
  invoke(call: Call, input: GetContactNoteInput): Promise<QueryAttempt<ContactNote>> {
    return getContactNote(this.client, call, input);
  }
}

/** Write a note attached to one or more contacts. */
export class CreateContactNoteOperation implements Mutation<CreateContactNoteInput, ContactNote> {
  /** Bind the authenticated client. */
  constructor(private readonly client: NimbleClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return CreateContactNoteDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Write a note attached to one or more contacts. */
  invoke(call: Call, input: CreateContactNoteInput): Promise<MutationAttempt<ContactNote>> {
    return createContactNote(this.client, call, input);
  }
}

/** Replace a Nimble contact note and its associations. */
export class UpdateContactNoteOperation implements Mutation<UpdateContactNoteInput, ContactNote> {
  /** Bind the authenticated client. */
  constructor(private readonly client: NimbleClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return UpdateContactNoteDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Replace a Nimble contact note and its associations. */
  invoke(call: Call, input: UpdateContactNoteInput): Promise<MutationAttempt<ContactNote>> {
    return updateContactNote(this.client, call, input);
  }
}

/** Delete a Nimble contact note. */
export class DeleteContactNoteOperation implements Mutation<DeleteContactNoteInput, DeletedContactNote> {
  /** Bind the authenticated client. */
  constructor(private readonly client: NimbleClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return DeleteContactNoteDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Delete a Nimble contact note. */
  invoke(call: Call, input: DeleteContactNoteInput): Promise<MutationAttempt<DeletedContactNote>> {
    return deleteContactNote(this.client, call, input);
  }
}

const emptyNote = (): ContactNote => ({ id: '', note: '', notePreview: '' });
const emptyNotesPage = (): ContactNotesPage => ({ notes: [], page: 0, pages: 0, perPage: 0, total: 0 });
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

async function searchContactIDs(
  client: NimbleClient, call: Call, input: SearchContactIDsInput,
): Promise<QueryAttempt<ContactIDsPage>> {
  const operation = 'searchContactIDs';
  if (!input.keyword.trim() || !validPage(input.page, input.perPage)) {
    return queryDefect(operation, emptyPage());
  }
  const params = new URLSearchParams({ keyword: input.keyword, page: String(input.page), per_page: String(input.perPage) });
  return read(client, call, operation, `/contacts/ids?${params}`, 'listed', emptyPage(), decodeContactIDsPage);
}

async function listContactNotes(
  client: NimbleClient, call: Call, input: ListContactNotesInput,
): Promise<QueryAttempt<ContactNotesPage>> {
  const operation = 'listContactNotes';
  if (!isContactID(input.contactId) || !validPage(input.page, input.perPage)) {
    return queryDefect(operation, emptyNotesPage());
  }
  const path = `/contacts/${input.contactId}/notes?page=${input.page}&per_page=${input.perPage}`;
  return read(client, call, operation, path, 'listed', emptyNotesPage(), decodeNotesPage, true);
}

async function getContactNote(
  client: NimbleClient, call: Call, input: GetContactNoteInput,
): Promise<QueryAttempt<ContactNote>> {
  const operation = 'getContactNote';
  if (!isContactID(input.noteId)) return queryDefect(operation, emptyNote());
  return read(client, call, operation, `/contacts/notes/${input.noteId}`, 'found', emptyNote(), decodeNote, true);
}

function validPage(page: number, perPage: number): boolean {
  return Number.isSafeInteger(page) && page >= 1 && Number.isSafeInteger(perPage) && perPage >= 1 && perPage <= 100;
}

function queryDefect<Output>(operation: string, empty: Output): QueryAttempt<Output> {
  return terminal(operation, 'defect', 'VALIDATION', 'the Nimble query input is invalid', empty);
}

async function read<Output>(
  client: NimbleClient, call: Call, operation: string, path: string, branch: string,
  empty: Output, decode: (document: unknown) => Output | undefined, hasNotFound = false,
): Promise<QueryAttempt<Output>> {
  const result = await client.exchange(call, operation, path, hasNotFound);
  if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
  if (result.failure) return newQueryBranch(result.branch!, empty, {}, result.failure);
  const output = decode(parseJSON(result.body!));
  return output ? newQueryBranch(branch, output) : invalid(operation, empty);
}

async function createContact(
  client: NimbleClient, call: Call, input: CreateContactInput,
): Promise<MutationAttempt<ContactMetadata>> {
  if (!input.firstName?.trim() && !input.lastName?.trim()) return mutationDefect('createContact', emptyContact());
  const fields = Object.fromEntries(
    [['first name', input.firstName], ['last name', input.lastName], ['email', input.emailAddress]]
      .filter(([, value]) => value)
      .map(([name, value]) => [name, [{ value }]]),
  );
  return create(client, call, CreateContactDefinition, '/contact', 200, { fields, record_type: 'person' },
    emptyContact(), decodeWrittenContact, decodeContact);
}

async function createContactNote(
  client: NimbleClient, call: Call, input: CreateContactNoteInput,
): Promise<MutationAttempt<ContactNote>> {
  const payload = notePayload(input);
  if (!payload) return mutationDefect('createContactNote', emptyNote());
  return create(client, call, CreateContactNoteDefinition, '/contacts/notes', 201, payload,
    emptyNote(), decodeNote, decodeReadBackNote);
}

async function updateContact(
  client: NimbleClient, call: Call, input: UpdateContactInput,
): Promise<MutationAttempt<ContactMetadata>> {
  const operation = 'updateContact';
  const fields = Object.entries(input.fields ?? {});
  if (!isContactID(input.contactId) || !fields.length || fields.some(([name, values]) => !name.trim() || !values?.length)) {
    return mutationDefect(operation, emptyContact());
  }
  const payload = {
    fields: Object.fromEntries(fields.map(([name, values]) => [
      name, values!.map(({ value, modifier }) => ({ value, ...(modifier ? { modifier } : {}) })),
    ])),
  };
  return repeatableWrite(client, call, operation, 'PUT', `/contact/${input.contactId}?type=1`,
    payload, emptyContact(), 'updated', body => decodeWrittenContact(parseJSON(body)));
}

async function updateContactNote(
  client: NimbleClient, call: Call, input: UpdateContactNoteInput,
): Promise<MutationAttempt<ContactNote>> {
  const operation = 'updateContactNote';
  const payload = notePayload(input);
  if (!isContactID(input.noteId) || !payload) return mutationDefect(operation, emptyNote());
  return repeatableWrite(client, call, operation, 'PUT', `/contacts/notes/${input.noteId}`,
    payload, emptyNote(), 'updated', body => decodeNote(parseJSON(body)));
}

async function deleteContact(
  client: NimbleClient, call: Call, input: DeleteContactInput,
): Promise<MutationAttempt<DeletedContact>> {
  const operation = 'deleteContact';
  const empty = { contactId: '' };
  if (!isContactID(input.contactId)) return mutationDefect(operation, empty);
  return repeatableWrite(client, call, operation, 'DELETE', `/contact/${input.contactId}`,
    undefined, empty, 'deleted', body => body.length === 0 ? { contactId: input.contactId } : undefined);
}

async function deleteContactNote(
  client: NimbleClient, call: Call, input: DeleteContactNoteInput,
): Promise<MutationAttempt<DeletedContactNote>> {
  const operation = 'deleteContactNote';
  const empty = { noteId: '' };
  if (!isContactID(input.noteId)) return mutationDefect(operation, empty);
  return repeatableWrite(client, call, operation, 'DELETE', `/contacts/notes/${input.noteId}`,
    undefined, empty, 'deleted', body => {
      const result = parseJSON(body);
      if (!isObject(result) || result.id !== input.noteId || result.error != null ||
          (result.success != null && result.success !== true)) return undefined;
      return { noteId: input.noteId };
    });
}

function notePayload(input: CreateContactNoteInput | UpdateContactNoteInput): object | undefined {
  if (!input.contactIds?.length || input.contactIds.length > 10 || !input.contactIds.every(isContactID) ||
      !input.note.trim() || !input.notePreview.trim()) return undefined;
  return { contact_ids: input.contactIds, note: input.note, note_preview: input.notePreview };
}

async function repeatableWrite<Output>(
  client: NimbleClient, call: Call, operation: string, method: string, path: string,
  payload: object | undefined, empty: Output, branch: string, decode: (body: Uint8Array) => Output | undefined,
): Promise<MutationAttempt<Output>> {
  const result = await client.send(call, method, path, payload);
  if (result.credentialsFailed) return mutationDefect(operation, empty, 'AUTHENTICATION');
  if (result.transportFailed) return retry(operation, 'TRANSPORT', 'Nimble request failed');
  const response = result.response!;
  const delay = retryAfter(result);
  if ([408, 429].includes(response.status) || response.status >= 500) {
    return retry(operation, 'AVAILABILITY', 'Nimble is temporarily unavailable', delay);
  }
  if (response.status !== 200) {
    if (!definiteRefusal(response.status, response.body)) return retry(operation, 'TRANSPORT', 'Nimble outcome is unknown', delay);
    if (response.status === 404) {
      return newMutationBranch('notFound', empty, {}, failure(operation, 'NOT_FOUND', 'resource not found'));
    }
    return newMutationBranch('providerRejected', empty, {}, failure(operation, 'PROVIDER_REJECTION', 'Nimble refused the request'));
  }
  const output = decode(response.body);
  return output ? newMutationBranch(branch, output) : retry(operation, 'PROTOCOL', 'Nimble returned an invalid receipt');
}

async function create<Output extends ContactMetadata | ContactNote>(
  client: NimbleClient, call: Call, definition: MutationDefinition, path: string, acceptedStatus: number,
  payload: object, empty: Output, decode: (document: unknown) => Output | undefined,
  decodeReadBack: (document: unknown, providerId: string) => Output | undefined,
): Promise<MutationAttempt<Output>> {
  const operation = definition.operation.operationId;
  const maxSends = definitionMaxSends(definition);
  let fence: Fence;
  try {
    fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs!, { maxSends });
  } catch {
    return mutationDefect(operation, empty, 'LOCAL_DEFECT');
  }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return retry(operation, 'AVAILABILITY', 'dispatch checkpoint is unreadable');
  const providerId = decision.marker?.providerId;
  if (providerId) return readBack(client, call, operation, path, empty, decodeReadBack, providerId);
  if (decision.kind === 'readBackRequired') {
    return unconfirmed(operation, empty, 'TRANSPORT', false);
  }
  const priorSends = decision.priorSendUpperBound ?? 0;
  const effectiveCap = maxSends >= 2 ? call.maxSendsOverride ?? maxSends : 1;
  let result: NimbleResponse;
  try {
    result = await fence.dispatch(signal => client.send(call, 'POST', path, payload, signal));
  } catch (error) {
    if (error instanceof CheckpointError || error instanceof InsufficientTimeError) {
      return retry(operation, 'AVAILABILITY', 'Nimble create was not dispatched');
    }
    result = { transportFailed: true };
  }
  return classifyCreate(operation, fence, result, acceptedStatus, empty, decode, priorSends, priorSends + 1 < effectiveCap);
}

async function classifyCreate<Output extends ContactMetadata | ContactNote>(
  operation: string, fence: Fence, result: NimbleResponse, acceptedStatus: number, empty: Output,
  decode: (document: unknown) => Output | undefined, priorSends: number, canResend: boolean,
): Promise<MutationAttempt<Output>> {
  if (result.credentialsFailed) {
    if (priorSends) return retry(operation, 'AUTHENTICATION', 'credentials are unavailable for recovery');
    try {
      await fence.recordNotSent();
    } catch {
      return retry(operation, 'AVAILABILITY', 'no-send checkpoint failed');
    }
    return mutationDefect(operation, empty, 'AUTHENTICATION');
  }
  const status = result.response?.status ?? 0;
  const delay = retryAfter(result);
  if (status === 429 || status === 503) {
    if (!await recordCanResend(fence)) return retry(operation, 'AVAILABILITY', 'retry checkpoint failed');
    return retry(operation, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Nimble temporarily rejected the create', delay);
  }
  if (result.transportFailed || status >= 500) return unconfirmed(operation, empty, 'AVAILABILITY', canResend, delay);
  const body = result.response!.body;
  if (status !== acceptedStatus) {
    const isRefusal = definiteRefusal(status, body);
    if (priorSends || !isRefusal) return unconfirmed(operation, empty, 'TRANSPORT', canResend, isRefusal ? 0 : delay);
    if (!await recordCanResend(fence)) return retry(operation, 'AVAILABILITY', 'refusal checkpoint failed');
    return newMutationBranch('providerRejected', empty, {}, failure(operation, 'PROVIDER_REJECTION', 'Nimble refused the create'));
  }
  const document = parseJSON(body);
  if (document === undefined && operation === 'createContact') {
    return unconfirmed(operation, empty, 'AVAILABILITY', canResend, delay);
  }
  const value = decode(document);
  if (!value) return unconfirmed(operation, empty, 'PROTOCOL', canResend);
  try {
    await fence.recordProviderId(value.id);
  } catch {
    // The provider confirmed acceptance.
  }
  return newMutationBranch('created', value, { providerObjectId: value.id });
}

async function readBack<Output extends ContactMetadata | ContactNote>(
  client: NimbleClient, call: Call, operation: string, path: string, empty: Output,
  decode: (document: unknown, providerId: string) => Output | undefined, providerId: string,
): Promise<MutationAttempt<Output>> {
  const result = await client.send(call, 'GET', `${path}/${encodeURIComponent(providerId)}`);
  const status = result.response?.status ?? 0;
  if (result.credentialsFailed || result.transportFailed || status === 429 || status >= 500) {
    return retry(operation, 'AVAILABILITY', 'Nimble read-back is unavailable', retryAfter(result));
  }
  if (status === 200) {
    const value = decode(parseJSON(result.response!.body), providerId);
    if (value) return newMutationBranch('created', value, { providerObjectId: value.id });
  }
  return newMutationUncertain(empty, failure(operation, 'TRANSPORT', 'created resource could not be confirmed by ID'),
    { providerObjectId: providerId });
}

function retryAfter(result: NimbleResponse): number {
  return parseRetryAfter(headerValue(result.response?.headers['retry-after']));
}

async function recordCanResend(fence: Fence): Promise<boolean> {
  try {
    await fence.recordCanResend();
    return true;
  } catch {
    return false;
  }
}

function definiteRefusal(status: number, body: Uint8Array): boolean {
  if (!refusalStatuses.has(status)) return false;
  const document = parseJSON(body);
  if (!isObject(document) || ['id', 'resource', 'contact', 'note', 'data', 'success'].some(
    key => document[key] != null && document[key] !== false,
  )) return false;
  if (hasText(document.error) || isObject(document.error) && hasText(document.error.message)) return true;
  const errors = document.errors;
  return Array.isArray(errors) &&
    errors.every(item => item === null || isObject(item) && (item.message == null || typeof item.message === 'string')) &&
    errors.some(item => isObject(item) && hasText(item.message));
}

function hasText(value: unknown): boolean {
  return typeof value === 'string' && Boolean(value.trim());
}

function decodeNotesPage(document: unknown): ContactNotesPage | undefined {
  const page = readPage(document);
  if (!page) return undefined;
  const notes: ContactNote[] = [];
  for (const item of page.resources) {
    const note = decodeNote(item, false);
    if (!note) return undefined;
    notes.push(note);
  }
  return { notes, ...page.metadata };
}

function decodeNote(document: unknown, checksError = true): ContactNote | undefined {
  if (!isObject(document) || !isContactID(document.id) || (checksError && document.error != null)) return undefined;
  const note = document.note ?? '';
  const notePreview = document.note_preview ?? '';
  if (typeof note !== 'string' || typeof notePreview !== 'string') return undefined;
  return { id: document.id, note, notePreview };
}

function decodeReadBackNote(document: unknown, providerId: string): ContactNote | undefined {
  const note = decodeNote(document);
  return note?.id === providerId ? note : undefined;
}

function decodeWrittenContact(document: unknown): ContactMetadata | undefined {
  if (!isObject(document) || document.error != null || !isContactID(document.id)) return undefined;
  return contactMetadata(document, document.id, true);
}

function mutationDefect<Output>(operation: string, empty: Output, kind: Failure['kind'] = 'VALIDATION'): MutationAttempt<Output> {
  return newMutationBranch('defect', empty, {}, failure(operation, kind, 'Nimble operation is not configured correctly'));
}

function retry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind, message), delay);
}

function unconfirmed<Output>(
  operation: string, empty: Output, kind: Failure['kind'], canResend: boolean, delay = 0,
): MutationAttempt<Output> {
  const cause = failure(operation, kind, 'Nimble create outcome is unknown');
  return canResend ? newMutationRetry(cause, delay) : newMutationUncertain(empty, cause);
}
