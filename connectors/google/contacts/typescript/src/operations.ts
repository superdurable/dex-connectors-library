// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry, type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { CheckpointError, InsufficientTimeError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { CreateContactDefinition, DeleteContactDefinition, GetContactDefinition, GetContactRevisionDefinition, ListContactsDefinition, UpdateContactDefinition } from './generated/definitions.js';
import type { Contact, ContactRevision, ContactsPage, CreateContactInput, DeleteContactInput, DeletedContact, GetContactInput, ListContactsInput, UpdateContactInput } from './generated/models.js';
import type { ContactsClient, ContactsExchange } from './client.js';

const resourcePattern = /^people\/[A-Za-z0-9_-]{1,128}$/;
const emptyContact = (): Contact => ({ resourceName: '', displayName: '', emailAddress: '' });
const emptyPage = (): ContactsPage => ({ contacts: [], nextPageToken: '' });

/** List one page of the connected user's contacts. */
export class ListContactsOperation implements Query<ListContactsInput, ContactsPage> {
  /** Bind the People API client. */ constructor(private readonly client: ContactsClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return ListContactsDefinition; }
  /** Send one bounded page request with a fixed field mask. */
  async invoke(call: Call, input: ListContactsInput): Promise<QueryAttempt<ContactsPage>> {
    const empty = emptyPage();
    const requestedPageSize = input?.pageSize ?? 0; const pageToken = input?.pageToken ?? '';
    if (!input || !Number.isSafeInteger(requestedPageSize) || requestedPageSize < 0 || requestedPageSize > 1000 || !validPageToken(pageToken))
      return queryBranch('listContacts', 'defect', empty, 'VALIDATION', 'contact page input is invalid');
    const pageSize = requestedPageSize || 100;
    const query: Record<string, readonly string[]> = { pageSize: [String(pageSize)], personFields: ['names,emailAddresses'] };
    if (pageToken) query.pageToken = [pageToken];
    const exchange = await this.client.request(call, `/v1/people/me/connections?${encodeQueryValues(query)}`);
    const failed = classifyRead('listContacts', exchange, empty);
    if (failed) return failed;
    const document = parseJSON(exchange.body);
    if (!isObject(document)) return queryBranch('listContacts', 'invalidResponse', empty, 'PROTOCOL', 'Google returned invalid contact page JSON');
    const entries = document.connections ?? [];
    const nextPageToken = document.nextPageToken ?? '';
    if (!Array.isArray(entries) || entries.length > pageSize || !validPageToken(nextPageToken))
      return queryBranch('listContacts', 'invalidResponse', empty, 'PROTOCOL', 'Google returned invalid contact page JSON');
    const contacts: Contact[] = [];
    for (const entry of entries) {
      const contact = projectContact(entry);
      if (!contact) return queryBranch('listContacts', 'invalidResponse', empty, 'PROTOCOL', 'Google returned an invalid contact resource');
      contacts.push(contact);
    }
    return newQueryBranch('listed', { contacts, nextPageToken });
  }
}

/** Get one contact by People API resource name. */
export class GetContactOperation implements Query<GetContactInput, Contact> {
  /** Bind the People API client. */ constructor(private readonly client: ContactsClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetContactDefinition; }
  /** Project only the first display name and email address. */
  async invoke(call: Call, input: GetContactInput): Promise<QueryAttempt<Contact>> {
    const empty = emptyContact();
    if (!input || !validResourceName(input.resourceName))
      return queryBranch('getContact', 'defect', empty, 'VALIDATION', 'contact resource name is invalid');
    const query = encodeQueryValues({ personFields: ['names,emailAddresses'] });
    const exchange = await this.client.request(call, `/v1/${input.resourceName}?${query}`);
    if (exchange.status === 404 && !exchange.error)
      return queryBranch('getContact', 'notFound', empty, 'PROVIDER_REJECTION', 'contact was not found');
    const failed = classifyRead('getContact', exchange, empty);
    if (failed) return failed;
    const contact = projectContact(parseJSON(exchange.body));
    if (!contact || contact.resourceName !== input.resourceName)
      return queryBranch('getContact', 'invalidResponse', empty, 'PROTOCOL', 'Google returned the wrong contact resource');
    return newQueryBranch('found', contact);
  }
}

/** Create one contact with a durable single-dispatch fence. */
export class CreateContactOperation implements Mutation<CreateContactInput, Contact> {
  /** Bind the People API client. */ constructor(private readonly client: ContactsClient) {}
  /** Return the generated Mutation contract. */ definition(): MutationDefinition { return CreateContactDefinition; }
  /** Record Call identity without sending it as a provider deduplication key. */ idempotencyKey(callId: string): string { return callId; }
  /**
   * Create one contact. A saved resource name is read back instead of resent, an unknown outcome is
   * resent while the send cap allows, and uncertain is selected only at the cap.
   */
  async invoke(call: Call, input: CreateContactInput): Promise<MutationAttempt<Contact>> {
    const empty = emptyContact();
    if (!validContactFields(input)) return mutationBranch('defect', empty, 'VALIDATION', 'contact name or email is invalid');
    const person: { names: Array<{ givenName: string; familyName?: string }>; emailAddresses?: Array<{ value: string }> } = {
      names: [{ givenName: input.givenName, ...(input.familyName ? { familyName: input.familyName } : {}) }],
    };
    if (input.emailAddress) person.emailAddresses = [{ value: input.emailAddress }];
    const body = Buffer.from(JSON.stringify(person));
    const operationMaxSends = definitionMaxSends(CreateContactDefinition);
    let fence: Fence;
    try { fence = newFence(call, 30_000, { maxSends: operationMaxSends }); }
    catch { return mutationBranch('defect', empty, 'LOCAL_DEFECT', 'Google Contacts dispatch fence is unavailable'); }
    const decision = fence.decide();
    const savedResourceName = decision.marker?.providerId ?? '';
    if (decision.kind === 'failClosed')
      return mutationRetry('AVAILABILITY', 'contact dispatch checkpoint is unreadable; no contact was sent in this attempt');
    if (decision.kind === 'readBackRequired') {
      if (savedResourceName) return this.readBackCreatedContact(call, savedResourceName);
      return mutationUncertain('TRANSPORT', 'contact creation reached the send cap without confirmation; inspect Contacts before creating another');
    }
    // Google returns a resource name only for a contact it created, so a saved one is never resent.
    if (decision.kind === 'readBackThenResendAllowed' && savedResourceName) return this.readBackCreatedContact(call, savedResourceName);
    const priorSendUpperBound = decision.priorSendUpperBound ?? 0;
    // This attempt's send is the last one the cap allows when no further send remains.
    const canResendUnknownOutcome = priorSendUpperBound + 1 < effectiveMaxSends(call, operationMaxSends);
    const hasPossibleEarlierSend = priorSendUpperBound > 0;
    const credential = await this.client.resolveToken(call);
    if (credential.error === 'credential')
      return localFailure(hasPossibleEarlierSend, 'AUTHENTICATION', 'connection credentials are unavailable or invalid');
    if (credential.error) {
      // After a possible earlier send, notSent would let the next attempt drop that send from the count.
      if (decision.kind === 'sendAllowed' && !hasPossibleEarlierSend) {
        try { await fence.recordNotSent(); }
        catch { return mutationRetry('TRANSPORT', 'credential refresh checkpoint is unavailable'); }
      }
      return mutationRetry('TRANSPORT', 'connection credentials could not be refreshed');
    }
    const path = `/v1/people:createContact?${encodeQueryValues({ personFields: ['names,emailAddresses'] })}`;
    let exchange: ContactsExchange;
    try { exchange = await fence.dispatch(signal => this.client.request(call, path, { method: 'POST', body, token: credential.token, signal })); }
    catch (error) {
      if (error instanceof CheckpointError || error instanceof InsufficientTimeError)
        return mutationRetry('TRANSPORT', 'contact dispatch was not started');
      return resendOrSelectUncertain(canResendUnknownOutcome, 'TRANSPORT', 'contact creation outcome is unknown');
    }
    const isSuccessStatus = exchange.status >= 200 && exchange.status < 300;
    if (exchange.error === 'request' && !isSuccessStatus) {
      if (exchange.isProvablyNotSent) {
        try { await fence.recordCanResend(); }
        catch { return resendOrSelectUncertain(canResendUnknownOutcome, 'TRANSPORT', 'contact creation outcome is unknown'); }
        return mutationRetry('TRANSPORT', 'Google could not be reached before sending');
      }
      return resendOrSelectUncertain(canResendUnknownOutcome, 'TRANSPORT', 'contact creation outcome is unknown');
    }
    if (exchange.status === 429 || exchange.status === 503) {
      try { await fence.recordCanResend(); }
      catch { return mutationRetry('AVAILABILITY', 'Google retry checkpoint is unavailable'); }
      return mutationRetry(exchange.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Google did not create the contact', exchange.retryAfterMs);
    }
    const contact = exchange.error ? undefined : projectContact(parseJSON(exchange.body));
    let isResourceNameSaved = false;
    if (contact) {
      try { await fence.recordProviderId(contact.resourceName); isResourceNameSaved = true; }
      catch { /* A lost provider ID heartbeat counts this send, so the cap still holds. */ }
    }
    if (isSuccessStatus && contact) return newMutationBranch('created', contact);
    // A 2xx proves Google created the contact; without its resource name it cannot be read back.
    if (isSuccessStatus) return mutationUncertain('PROTOCOL', 'Google accepted the contact but returned no usable resource name; inspect Contacts before creating another');
    if (contact) {
      // A resource name proves the create despite the status, so it is read back and never resent.
      const message = `Google returned a contact resource name with HTTP ${exchange.status}`;
      if (isResourceNameSaved) return mutationRetry('PROTOCOL', `${message}; the next attempt reads it back`, exchange.retryAfterMs);
      return mutationUncertain('PROTOCOL', `${message}, and its checkpoint failed; inspect Contacts before creating another`);
    }
    // A refusal whose body cannot be read safely might hide a resource name, so its outcome is unknown.
    if (definiteRefusalStatuses.has(exchange.status) && !exchange.error) return rejectOrSelectUncertain(fence, hasPossibleEarlierSend, exchange.status);
    return resendOrSelectUncertain(canResendUnknownOutcome, 'AVAILABILITY', `contact creation outcome is unknown after HTTP ${exchange.status}`, exchange.retryAfterMs);
  }

  /** Confirm a contact whose resource name an earlier attempt saved. */
  private async readBackCreatedContact(call: Call, resourceName: string): Promise<MutationAttempt<Contact>> {
    if (!validResourceName(resourceName))
      return mutationUncertain('PROTOCOL', 'the saved contact resource name is invalid; inspect Contacts before creating another');
    const exchange = await this.client.request(call, `/v1/${resourceName}?${encodeQueryValues({ personFields: ['names,emailAddresses'] })}`);
    if (exchange.error === 'credential')
      return mutationUncertain('AUTHENTICATION', 'contact read-back credentials are unavailable; reconnect the connection to confirm the contact');
    if (exchange.error === 'refresh' || exchange.error === 'request') return mutationRetry('TRANSPORT', 'contact read-back request failed');
    if (exchange.status === 429) return mutationRetry('RATE_LIMIT', 'Google rate limited the contact read-back', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500)
      return mutationRetry('AVAILABILITY', 'Google Contacts is temporarily unavailable for read-back', exchange.retryAfterMs);
    const contact = exchange.status !== 200 || exchange.error ? undefined : projectContact(parseJSON(exchange.body));
    if (!contact || contact.resourceName !== resourceName)
      return mutationUncertain('PROTOCOL', 'contact read-back could not confirm the contact; inspect Contacts before creating another');
    return newMutationBranch('created', contact);
  }
}

// Only these statuses prove Google refused a write; every other status is an unknown outcome.
const definiteRefusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

/** Retry a possibly created contact while the send cap allows another send. */
function resendOrSelectUncertain(canResendUnknownOutcome: boolean, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Contact> {
  // The claim stays the last marker, so the next attempt counts this send.
  if (canResendUnknownOutcome) return mutationRetry(kind, message, delay);
  return mutationUncertain(kind, `${message}; the send cap is reached, so inspect Contacts before creating another`);
}
/** Select providerRejected only when no earlier send may have created the contact. */
async function rejectOrSelectUncertain(fence: Fence, hasPossibleEarlierSend: boolean, status: number): Promise<MutationAttempt<Contact>> {
  const kind: Failure['kind'] = status === 401 ? 'AUTHENTICATION' : status === 403 ? 'AUTHORIZATION' : 'PROVIDER_REJECTION';
  const message = `Google rejected HTTP ${status}`;
  if (hasPossibleEarlierSend) return mutationUncertain(kind, `${message} after an earlier unconfirmed send; inspect Contacts before creating another`);
  try { await fence.recordCanResend(); }
  catch { /* The refusal ends the Step, so a lost checkpoint cannot cause a resend. */ }
  return mutationBranch('providerRejected', emptyContact(), kind, message);
}
/** Select defect only when no earlier send of this call may have created the contact. */
function localFailure(hasPossibleEarlierSend: boolean, kind: Failure['kind'], message: string): MutationAttempt<Contact> {
  if (hasPossibleEarlierSend) return mutationUncertain(kind, `${message} after an earlier unconfirmed send; inspect Contacts before creating another`);
  return mutationBranch('defect', emptyContact(), kind, message);
}
function effectiveMaxSends(call: Call, operationMaxSends: number): number {
  return operationMaxSends >= 2 ? call.maxSendsOverride ?? operationMaxSends : 1;
}

function classifyRead<Output>(operation: string, exchange: ContactsExchange, empty: Output): QueryAttempt<Output> | undefined {
  if (exchange.error === 'credential') return queryBranch(operation, 'defect', empty, 'AUTHENTICATION', 'connection credentials are unavailable or invalid');
  if (exchange.error === 'request' || exchange.error === 'refresh') return queryRetry(operation, 'TRANSPORT', 'Google Contacts request failed');
  if (exchange.status === 429) return queryRetry(operation, 'RATE_LIMIT', 'Google rate limited the request', exchange.retryAfterMs);
  if (exchange.status === 408 || exchange.status >= 500) return queryRetry(operation, 'AVAILABILITY', 'Google Contacts is temporarily unavailable', exchange.retryAfterMs);
  if (exchange.status !== 200) return queryBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION', `Google rejected HTTP ${exchange.status}`);
  if (exchange.error === 'tooLarge') return queryBranch(operation, 'invalidResponse', empty, 'RESPONSE_TOO_LARGE', 'Google response exceeded the configured limit');
  return undefined;
}
function projectContact(value: unknown): Contact | undefined {
  if (!isObject(value) || !validResourceName(value.resourceName)) return undefined;
  const names = value.names ?? []; const emails = value.emailAddresses ?? [];
  if (!Array.isArray(names) || !Array.isArray(emails) ||
    names.some(name => !isObject(name) || typeof (name.displayName ?? '') !== 'string') ||
    emails.some(email => !isObject(email) || typeof (email.value ?? '') !== 'string')) return undefined;
  const firstName = names[0] as Record<string, unknown> | undefined;
  const firstEmail = emails[0] as Record<string, unknown> | undefined;
  return { resourceName: value.resourceName, displayName: firstName?.displayName as string ?? '', emailAddress: firstEmail?.value as string ?? '' };
}
function validResourceName(value: unknown): value is string { return typeof value === 'string' && resourcePattern.test(value); }
function validPageToken(value: unknown): value is string { return typeof value === 'string' && Buffer.byteLength(value) <= 4096 && !/[\r\n]/.test(value); }
function validContactFields(input: CreateContactInput): boolean {
  if (!input) return false;
  const { givenName, familyName = '', emailAddress = '' } = input;
  if (typeof givenName !== 'string' || typeof familyName !== 'string' || typeof emailAddress !== 'string') return false;
  if (![givenName, familyName, emailAddress].every(value => Buffer.from(value).toString('utf8') === value)) return false;
  if (!givenName.trim() || Buffer.byteLength(givenName) > 256 || Buffer.byteLength(familyName) > 256 || Buffer.byteLength(emailAddress) > 320) return false;
  return !/[\r\n]/.test(emailAddress) && (!emailAddress || (emailAddress.includes('@') && !/[ \t]/.test(emailAddress)));
}
function queryBranch<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind'], message: string): QueryAttempt<Output> {
  return newQueryBranch(branch, empty, {}, failure(operation, kind, message));
}
function queryRetry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): QueryAttempt<Output> {
  return newQueryRetry(failure(operation, kind, message), delay);
}
function mutationBranch(branch: string, empty: Contact, kind: Failure['kind'], message: string): MutationAttempt<Contact> {
  return newMutationBranch(branch, empty, {}, failure('createContact', kind, message));
}
function mutationRetry(kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Contact> {
  return newMutationRetry(failure('createContact', kind, message), delay);
}
function mutationUncertain(kind: Failure['kind'], message: string): MutationAttempt<Contact> {
  return newMutationUncertain(emptyContact(), failure('createContact', kind, message), {});
}
function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { kind, provider: 'google-contacts', operation, message }; }
function encodeQueryValues(values: Record<string, readonly string[]>): string {
  const escape = (value: string): string => encodeURIComponent(value)
    .replace(/[!'()*]/g, character => `%${character.charCodeAt(0).toString(16).toUpperCase()}`)
    .replace(/%20/g, '+');
  const fields: string[] = [];
  for (const key of Object.keys(values).sort()) for (const value of values[key] ?? []) fields.push(`${escape(key)}=${escape(value)}`);
  return fields.join('&');
}
function isObject(value: unknown): value is Record<string, unknown> { return typeof value === 'object' && value !== null && !Array.isArray(value); }
function parseJSON(body: Uint8Array): unknown { try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; } }

const revisionFields = 'names,emailAddresses,metadata';
const replacementFields = 'names,emailAddresses';

/** Read the CONTACT source revision required for a guarded update. */
export class GetContactRevisionOperation implements Query<GetContactInput, ContactRevision> {
  /** Bind the People API client. */
  constructor(private readonly client: ContactsClient) {}
  /** Return the generated revision Query contract. */
  definition(): QueryDefinition { return GetContactRevisionDefinition; }
  /** Project the matching contact and its source etag. */
  async invoke(call: Call, input: GetContactInput): Promise<QueryAttempt<ContactRevision>> {
    const operation = 'getContactRevision';
    const empty = { ...emptyContact(), etag: '' };
    if (!input || !validResourceName(input.resourceName))
      return queryBranch(operation, 'defect', empty, 'VALIDATION', 'contact resource name is invalid');
    const exchange = await this.client.request(call, revisionPath(input.resourceName));
    if (exchange.status === 404 && !exchange.error)
      return queryBranch(operation, 'notFound', empty, 'PROVIDER_REJECTION', 'contact was not found');
    const failed = classifyRead(operation, exchange, empty);
    if (failed) return failed;
    const person = parseWritePerson(exchange.body);
    const contact = projectContact(person);
    if (!person || !contact || contact.resourceName !== input.resourceName)
      return queryBranch(operation, 'invalidResponse', empty, 'PROTOCOL', 'Google returned the wrong contact resource');
    const metadata = isObject(person.metadata) ? person.metadata : {};
    const sources = Array.isArray(metadata.sources) ? metadata.sources : [];
    for (const source of sources) {
      if (isObject(source) && source.type === 'CONTACT' && validEtag(source.etag))
        return newQueryBranch('found', { ...contact, etag: source.etag });
    }
    return queryBranch(operation, 'invalidResponse', empty, 'PROTOCOL', 'Google returned no usable contact source etag');
  }
}

/** Replace the name and email only at a matching CONTACT source revision. */
export class UpdateContactOperation implements Mutation<UpdateContactInput, Contact> {
  /** Bind the People API client. */
  constructor(private readonly client: ContactsClient) {}
  /** Return the generated update Mutation contract. */
  definition(): MutationDefinition { return UpdateContactDefinition; }
  /** Correlate the guarded update across retries. */
  idempotencyKey(callId: string): string { return callId; }

  /** Replace contact fields and read back when Google reports a stale revision. */
  async invoke(call: Call, input: UpdateContactInput): Promise<MutationAttempt<Contact>> {
    const operation = 'updateContact';
    const empty = emptyContact();
    if (!input || !validResourceName(input.resourceName) || !validEtag(input.etag) || !validContactFields(input))
      return writeBranch(operation, 'defect', empty, 'VALIDATION', 'contact update input is invalid');
    const body = Buffer.from(JSON.stringify({
      resourceName: input.resourceName,
      metadata: { sources: [{ type: 'CONTACT', etag: input.etag }] },
      names: [{ givenName: input.givenName, ...(input.familyName ? { familyName: input.familyName } : {}) }],
      emailAddresses: input.emailAddress ? [{ value: input.emailAddress }] : [],
    }));
    const query = encodeQueryValues({ personFields: [replacementFields], updatePersonFields: [replacementFields] });
    const exchange = await this.client.request(call, `/v1/${input.resourceName}:updateContact?${query}`, { method: 'PATCH', body });
    if (exchange.error === 'credential') return writeCredentialFailure(operation, 'update', exchange, empty);
    if (exchange.status === 404 && !exchange.error && isDefiniteWriteRefusal(exchange))
      return writeBranch(operation, 'notFound', empty, 'PROVIDER_REJECTION', 'contact was not found');
    if (exchange.status === 412 || (exchange.status === 400 && Buffer.from(exchange.body).includes('failedPrecondition')))
      return this.confirmUpdate(call, input);
    if (exchange.error || exchange.status === 429 || exchange.status === 408 || exchange.status >= 500)
      return writeRetry(operation, 'AVAILABILITY', 'Google Contacts update is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status !== 200) {
      if (!isDefiniteWriteRefusal(exchange))
        return writeRetry(operation, 'AVAILABILITY', 'contact response does not prove refusal', exchange.retryAfterMs);
      return writeBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION', `Google rejected HTTP ${exchange.status}`);
    }
    const contact = projectContact(parseWritePerson(exchange.body));
    if (!contact || contact.resourceName !== input.resourceName)
      return writeRetry(operation, 'PROTOCOL', 'Google returned an invalid updated contact');
    return newMutationBranch('updated', contact);
  }

  private async confirmUpdate(call: Call, input: UpdateContactInput): Promise<MutationAttempt<Contact>> {
    const operation = 'updateContact';
    const exchange = await this.client.request(call, revisionPath(input.resourceName));
    if (exchange.error || exchange.status !== 200)
      return writeRetry(operation, 'AVAILABILITY', 'contact revision could not be confirmed', exchange.retryAfterMs);
    const person = parseWritePerson(exchange.body);
    const contact = projectContact(person);
    if (!person || !contact || contact.resourceName !== input.resourceName)
      return writeRetry(operation, 'PROTOCOL', 'Google returned an invalid contact revision');
    const name: unknown = Array.isArray(person.names) ? person.names[0] : undefined;
    if (isObject(name) && name.givenName === input.givenName &&
        (name.familyName ?? '') === (input.familyName ?? '') && contact.emailAddress === (input.emailAddress ?? ''))
      return newMutationBranch('updated', contact);
    return writeRetry(operation, 'AVAILABILITY', 'contact update could not be confirmed');
  }
}

/** Delete a contact and treat a confirmed absence as completion. */
export class DeleteContactOperation implements Mutation<DeleteContactInput, DeletedContact> {
  /** Bind the People API client. */
  constructor(private readonly client: ContactsClient) {}
  /** Return the generated deletion Mutation contract. */
  definition(): MutationDefinition { return DeleteContactDefinition; }
  /** Correlate repeated deletions through one Dex Call ID. */
  idempotencyKey(callId: string): string { return callId; }

  /** Delete by resource name and verify Google's confirmation. */
  async invoke(call: Call, input: DeleteContactInput): Promise<MutationAttempt<DeletedContact>> {
    const operation = 'deleteContact';
    const empty = { resourceName: '' };
    if (!input || !validResourceName(input.resourceName))
      return writeBranch(operation, 'defect', empty, 'VALIDATION', 'contact resource name is invalid');
    const exchange = await this.client.request(call, `/v1/${input.resourceName}:deleteContact`, { method: 'DELETE' });
    if (exchange.error === 'credential') return writeCredentialFailure(operation, 'deletion', exchange, empty);
    if (exchange.error) return writeRetry(operation, 'TRANSPORT', 'contact deletion response failed');
    const result = { resourceName: input.resourceName };
    if (exchange.status === 204) return newMutationBranch('deleted', result);
    if (exchange.status === 200) {
      const confirmation = parseJSON(exchange.body);
      if (confirmation === null || (isObject(confirmation) && Object.keys(confirmation).length === 0))
        return newMutationBranch('deleted', result);
      return writeRetry(operation, 'PROTOCOL', 'Google returned an unconfirmed deletion response');
    }
    if (exchange.status === 429)
      return writeRetry(operation, 'RATE_LIMIT', 'Google rate limited the deletion', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500)
      return writeRetry(operation, 'AVAILABILITY', 'contact deletion is temporarily unavailable', exchange.retryAfterMs);
    const isDefiniteRefusal = isDefiniteWriteRefusal(exchange);
    if (exchange.status === 404 && isDefiniteRefusal) return newMutationBranch('deleted', result);
    if (!isDefiniteRefusal) {
      const evidence = exchange.status === 404 ? 'absence' : 'refusal';
      return writeRetry(operation, 'AVAILABILITY', `contact deletion response does not prove ${evidence}`, exchange.retryAfterMs);
    }
    return writeBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION', `Google rejected HTTP ${exchange.status}`);
  }
}

function revisionPath(resourceName: string): string {
  const query = encodeQueryValues({ personFields: [revisionFields] });
  return `/v1/${resourceName}?${query}`;
}

function validEtag(value: unknown): value is string {
  return typeof value === 'string' && value !== '' && Buffer.byteLength(value) <= 1024 && Buffer.from(value).toString('utf8') === value;
}

function parseWritePerson(body: Uint8Array): Record<string, unknown> | undefined {
  const person = parseJSON(body);
  if (!isObject(person) || (person.metadata != null && !isObject(person.metadata))) return undefined;
  const metadata = isObject(person.metadata) ? person.metadata : {};
  if (!validStringFields(person.names, ['givenName', 'familyName']) || !validStringFields(metadata.sources, ['type', 'etag']))
    return undefined;
  return person;
}

function validStringFields(value: unknown, keys: readonly string[]): boolean {
  return value == null || (Array.isArray(value) && value.every(
    (item: unknown) => item === null || (isObject(item) && keys.every(key => item[key] == null || typeof item[key] === 'string')),
  ));
}

function isDefiniteWriteRefusal(exchange: ContactsExchange): boolean {
  if (!definiteRefusalStatuses.has(exchange.status)) return false;
  const envelope = parseJSON(exchange.body);
  if (!isObject(envelope) || envelope.resourceName != null || !isObject(envelope.error)) return false;
  const { code, message, status } = envelope.error;
  return code === exchange.status && typeof message === 'string' && message !== '' && typeof status === 'string' && status !== '';
}

function writeCredentialFailure<Output>(operation: string, action: string, exchange: ContactsExchange, empty: Output): MutationAttempt<Output> {
  if (exchange.status) return writeRetry(operation, 'AVAILABILITY', `contact ${action} response cannot be confirmed`);
  return writeBranch(operation, 'defect', empty, 'AUTHENTICATION', 'connection credentials are unavailable or invalid');
}

function writeBranch<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind'], message: string): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, {}, failure(operation, kind, message));
}

function writeRetry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind, message), delay);
}
