// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { isIP } from 'node:net';
import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type CallID, type Failure, type IdempotencyKey, type Mutation, type MutationAttempt,
  type MutationDefinition, type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence } from '@superdurable/connectors-sdk/singledispatch';
import * as definitions from './generated/definitions.js';
import * as models from './generated/models.js';
import type { ConstantContactClient, Exchange } from './client.js';
import { contactIDPattern, decodeContactDocument } from './wire.js';

type Kind = Failure['kind'];
type Document = Record<string, unknown>;
type Decode<Output> = (raw: unknown) => Output;

interface Outcome {
  branch?: string;
  kind: Kind;
  message: string;
  delay?: number;
}

abstract class Operation<Input, Output> {
  protected abstract readonly operation: string;
  constructor(protected readonly client: ConstantContactClient) {}
  abstract invoke(call: Call, input: Input): Promise<QueryAttempt<Output> | MutationAttempt<Output>>;

  protected failure(outcome: Outcome): Failure {
    return { provider: 'constantcontact', operation: this.operation, kind: outcome.kind, message: outcome.message };
  }
}

abstract class ReadOperation<Input, Output> extends Operation<Input, Output> implements Query<Input, Output> {
  protected abstract readonly contract: QueryDefinition;
  abstract override invoke(call: Call, input: Input): Promise<QueryAttempt<Output>>;

  /** Return the manifest-generated Query definition. */
  definition(): QueryDefinition { return this.contract; }

  protected defect(empty: Output, message: string): QueryAttempt<Output> {
    return newQueryBranch('defect', empty, {}, this.failure({ kind: 'VALIDATION', message }));
  }

  protected async read(call: Call, path: string, branch: string, empty: Output, decode: Decode<Output>): Promise<QueryAttempt<Output>> {
    const exchange = await this.client.request(call, 'GET', path);
    let outcome = responseFailure(this.operation, exchange, branch === 'found');
    if (!outcome) {
      if (exchange.status !== 200) outcome = rejected(exchange.status, branch === 'found');
      else {
        try { return newQueryBranch(branch, decode(parseProviderJSON(exchange))); }
        catch { outcome = { branch: 'invalidResponse', kind: 'PROTOCOL', message: 'Constant Contact response is invalid' }; }
      }
    }
    return outcome.branch
      ? newQueryBranch(outcome.branch, empty, {}, this.failure(outcome))
      : newQueryRetry(this.failure(outcome), outcome.delay);
  }
}

interface WriteRequest<Output> {
  method: 'PUT' | 'DELETE';
  path: string;
  branch: string;
  empty: Output;
  decode: Decode<Output>;
  statuses: readonly number[];
  payload?: Document;
  protocolDelay?: boolean;
}

interface Creation<Input, Output> {
  path: string;
  payload: Document;
  empty: Output;
  decode: Decode<Output>;
  input: Input;
  readBack: (client: ConstantContactClient, call: Call, input: Input) => Promise<Output | undefined>;
  identify: (output: Output) => string;
  subject: 'contact' | 'list' | 'segment';
}

abstract class WriteOperation<Input, Output> extends Operation<Input, Output> implements Mutation<Input, Output> {
  protected abstract readonly contract: MutationDefinition;
  abstract override invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;

  /** Return the manifest-generated Mutation definition. */
  definition(): MutationDefinition { return this.contract; }

  /** Correlate every attempt with its original call. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  protected outcome(empty: Output, outcome: Outcome): MutationAttempt<Output> {
    if (outcome.branch === 'uncertain') return newMutationUncertain(empty, this.failure(outcome));
    if (outcome.branch) return newMutationBranch(outcome.branch, empty, {}, this.failure(outcome));
    return newMutationRetry(this.failure(outcome), outcome.delay);
  }

  protected defect(empty: Output, message: string): MutationAttempt<Output> {
    return this.outcome(empty, { branch: 'defect', kind: 'VALIDATION', message });
  }

  protected async write(call: Call, request: WriteRequest<Output>): Promise<MutationAttempt<Output>> {
    const exchange = await this.client.request(call, request.method, request.path, request.payload);
    let outcome = responseFailure(this.operation, exchange, true, true);
    if (!outcome) {
      if (!request.statuses.includes(exchange.status)) outcome = {
        kind: 'AVAILABILITY', message: 'Constant Contact write outcome is unknown', delay: exchange.retryAfterMs,
      };
      else {
        try {
          const raw = exchange.status === 204 ? undefined : parseProviderJSON(exchange);
          return newMutationBranch(request.branch, request.decode(raw));
        } catch {
          outcome = { kind: 'PROTOCOL', message: 'Constant Contact write response is invalid',
            delay: request.protocolDelay ? exchange.retryAfterMs : 0 };
        }
      }
    }
    return this.outcome(request.empty, outcome);
  }

  protected async create(call: Call, request: Creation<Input, Output>): Promise<MutationAttempt<Output>> {
    const { empty, subject } = request;
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: ReturnType<typeof newFence>;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs!, { maxSends }); }
    catch { return this.outcome(empty, { branch: 'defect', kind: 'LOCAL_DEFECT', message: 'dispatch fence unavailable' }); }
    const decision = await fence.decide();
    const checkpoint = { kind: 'AVAILABILITY', message: 'dispatch checkpoint unavailable' } as const;
    const uncertain = { branch: 'uncertain', kind: 'TRANSPORT', message: `previous ${subject} creation cannot be confirmed` } as const;
    if (decision.kind === 'failClosed') return this.outcome(empty, checkpoint);
    const priorSends = decision.priorSendUpperBound ?? 0;
    if (priorSends || decision.kind !== 'sendAllowed') {
      let recovered: Output | undefined;
      try { recovered = await request.readBack(this.client, call, request.input); }
      catch { return this.outcome(empty, { kind: 'AVAILABILITY', message: `${subject} read-back unavailable` }); }
      if (recovered !== undefined && request.identify(recovered) === decision.marker?.providerId)
        return newMutationBranch('created', recovered);
      if (decision.kind === 'readBackRequired') return this.outcome(empty, uncertain);
    }
    const dispatch = await this.client.prepareRequest(call, 'POST', request.path, request.payload);
    if (typeof dispatch !== 'function') {
      try { await fence.recordNotSent(); }
      catch {
        if (subject === 'segment') return this.outcome(empty, checkpoint);
      }
      if (dispatch.error === 'credential' && !priorSends) return this.outcome(empty, {
        branch: 'defect', kind: 'AUTHENTICATION', message: 'Constant Contact credentials are unavailable or invalid',
      });
      return this.outcome(empty, { kind: 'AVAILABILITY', message: 'Constant Contact credentials could not be refreshed' });
    }

    let exchange: Exchange;
    try { exchange = await fence.dispatch(dispatch); }
    catch (error) {
      if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError)
        return this.outcome(empty, checkpoint);
      return this.outcome(empty, { kind: 'TRANSPORT', message: `${subject} creation outcome is unknown` });
    }
    if (exchange.status === 429 || exchange.status === 503) {
      if (!await recordRefusal(fence)) return this.outcome(empty, checkpoint);
      return this.outcome(empty, { kind: exchange.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY',
        message: `Constant Contact did not create the ${subject}`, delay: exchange.retryAfterMs });
    }
    if (exchange.error || exchange.status === 408 || exchange.status >= 500)
      return this.outcome(empty, { kind: 'TRANSPORT', message: `${subject} creation outcome is unknown` });
    if (exchange.status >= 400) {
      if (priorSends || !definiteRefusal(exchange)) return this.outcome(empty, priorSends + 1 >= maxSends ? uncertain
        : { kind: 'AVAILABILITY', message: `${subject} creation outcome is unknown` });
      if (!await recordRefusal(fence)) return this.outcome(empty, checkpoint);
      return this.outcome(empty, rejected(exchange.status, false, 'PROVIDER_REJECTION'));
    }
    let output: Output;
    try {
      if (exchange.status !== 200 && exchange.status !== 201) throw new Error('unexpected creation status');
      output = request.decode(parseProviderJSON(exchange));
    } catch {
      return this.outcome(empty, { kind: 'PROTOCOL', message: `${subject} creation response is invalid` });
    }
    try { await fence.recordProviderId(request.identify(output)); }
    catch {
      if (subject === 'segment') return this.outcome(empty, checkpoint);
    }
    return newMutationBranch('created', output);
  }
}

/** Read a segment and its complete selection criteria. */
export class GetSegmentOperation extends ReadOperation<models.GetSegmentInput, models.SegmentMetadata> {
  protected readonly contract = definitions.GetSegmentDefinition;
  protected readonly operation = 'getSegment';

  /** Bind the provider client. */
  constructor(client: ConstantContactClient) { super(client); }

  /** Read a segment and its complete selection criteria. */
  override async invoke(call: Call, input: models.GetSegmentInput): Promise<QueryAttempt<models.SegmentMetadata>> {
    const empty: models.SegmentMetadata = { segmentId: 0, name: '' };
    const id = segmentID(input.segmentId);
    if (!id) return this.defect(empty, 'segment ID must be positive');
    return this.read(call, '/segments/' + id, 'found', empty, fullSegment);
  }
}

/** Read a bounded page of segments. */
export class ListSegmentsOperation extends ReadOperation<models.ListSegmentsInput, models.SegmentsPage> {
  protected readonly contract = definitions.ListSegmentsDefinition;
  protected readonly operation = 'listSegments';

  /** Bind the provider client. */
  constructor(client: ConstantContactClient) { super(client); }

  /** Read a bounded page of segments. */
  override async invoke(call: Call, input: models.ListSegmentsInput): Promise<QueryAttempt<models.SegmentsPage>> {
    const empty: models.SegmentsPage = { segments: [] };
    const { limit = 0, cursor: next = '', sortBy = '' } = input;
    if (!range(limit, 1000) || !['', 'date', 'name'].includes(sortBy) || !bounded(next, 4096))
      return this.defect(empty, 'invalid segment page options');
    return this.read(call, pathWith('/segments', { limit, next, sort_by: sortBy }), 'listed', empty, segmentsPage);
  }
}

/** Create a uniquely named segment with complete selection criteria. */
export class CreateSegmentOperation extends WriteOperation<models.CreateSegmentInput, models.SegmentMetadata> {
  protected readonly contract = definitions.CreateSegmentDefinition;
  protected readonly operation = 'createSegment';

  /** Bind the provider client. */
  constructor(client: ConstantContactClient) { super(client); }

  /** Create a uniquely named segment with complete selection criteria. */
  override async invoke(call: Call, input: models.CreateSegmentInput): Promise<MutationAttempt<models.SegmentMetadata>> {
    const empty: models.SegmentMetadata = { segmentId: 0, name: '' };
    if (!validSegment(input.name, input.segmentCriteria)) return this.defect(empty, 'invalid segment settings');
    return this.create(call, {
      path: '/segments', payload: segmentPayload(input), empty, decode: fullSegment, input, readBack: findSegment,
      identify: value => segmentID(value.segmentId), subject: 'segment',
    });
  }
}

/** Replace one segment's name and complete criteria. */
export class UpdateSegmentOperation extends WriteOperation<models.UpdateSegmentInput, models.SegmentMetadata> {
  protected readonly contract = definitions.UpdateSegmentDefinition;
  protected readonly operation = 'updateSegment';

  /** Bind the provider client. */
  constructor(client: ConstantContactClient) { super(client); }

  /** Replace one segment's name and complete criteria. */
  override async invoke(call: Call, input: models.UpdateSegmentInput): Promise<MutationAttempt<models.SegmentMetadata>> {
    const empty: models.SegmentMetadata = { segmentId: 0, name: '' };
    const id = segmentID(input.segmentId);
    if (!id || !validSegment(input.name, input.segmentCriteria)) return this.defect(empty, 'invalid segment settings');
    return this.write(call, { method: 'PUT', path: '/segments/' + id, branch: 'updated', empty,
      decode: fullSegment, statuses: [200], payload: segmentPayload(input), protocolDelay: true });
  }
}

/** Remove one segment from the active collection. */
export class DeleteSegmentOperation extends WriteOperation<models.DeleteSegmentInput, models.DeleteSegmentOutput> {
  protected readonly contract = definitions.DeleteSegmentDefinition;
  protected readonly operation = 'deleteSegment';

  /** Bind the provider client. */
  constructor(client: ConstantContactClient) { super(client); }

  /** Remove one segment from the active collection. */
  override async invoke(call: Call, input: models.DeleteSegmentInput): Promise<MutationAttempt<models.DeleteSegmentOutput>> {
    const empty: models.DeleteSegmentOutput = { segmentId: 0 };
    const id = segmentID(input.segmentId);
    if (!id) return this.defect(empty, 'segment ID must be positive');
    return this.write(call, { method: 'DELETE', path: '/segments/' + id, branch: 'deleted', empty,
      decode: () => ({ segmentId: input.segmentId }), statuses: [204] });
  }
}

/** Read the current state and progress of one recent bulk activity. */
export class GetActivityOperation extends ReadOperation<models.GetActivityInput, models.ActivityMetadata> {
  protected readonly contract = definitions.GetActivityDefinition;
  protected readonly operation = 'getActivity';

  /** Bind the provider client. */
  constructor(client: ConstantContactClient) { super(client); }

  /** Read the current state and progress of one recent bulk activity. */
  override async invoke(call: Call, input: models.GetActivityInput): Promise<QueryAttempt<models.ActivityMetadata>> {
    const empty: models.ActivityMetadata = { activityId: '', state: '', percentDone: 0 };
    if (!contactIDPattern.test(input.activityId)) return this.defect(empty, 'activity ID must be a UUID');
    return this.read(call, '/activities/' + input.activityId, 'found', empty, activity);
  }
}

/** Read recent bulk activity states retained for ten days. */
export class ListActivitiesOperation extends ReadOperation<models.ListActivitiesInput, models.ActivitiesPage> {
  protected readonly contract = definitions.ListActivitiesDefinition;
  protected readonly operation = 'listActivities';

  /** Bind the provider client. */
  constructor(client: ConstantContactClient) { super(client); }

  /** Read recent bulk activity states retained for ten days. */
  override async invoke(call: Call, input: models.ListActivitiesInput): Promise<QueryAttempt<models.ActivitiesPage>> {
    const empty: models.ActivitiesPage = { activities: [] };
    const maximum = input.maxItems ?? 0;
    if (!range(maximum, 1000)) return this.defect(empty, 'maxItems must be 1 through 1000');
    return this.read(call, '/activities', 'listed', empty, raw => {
      const activities = collection(raw, 'activities').map(activity);
      return { activities: maximum ? activities.slice(0, maximum) : activities };
    });
  }
}

/** Create an email contact with its documented permission and source. */
export class CreateContactOperation extends WriteOperation<models.CreateContactInput, models.ContactMetadata> {
  protected readonly contract = definitions.CreateContactDefinition;
  protected readonly operation = 'createContact';

  /** Bind the provider client. */
  constructor(client: ConstantContactClient) { super(client); }

  /** Create an email contact with its documented permission and source. */
  override async invoke(call: Call, input: models.CreateContactInput): Promise<MutationAttempt<models.ContactMetadata>> {
    const empty: models.ContactMetadata = { contactId: '' };
    const { emailAddress, firstName = '', lastName = '', emailPermission, createSource } = input;
    if (!validEmail(emailAddress) || !bounded(firstName, 50) || !bounded(lastName, 50) ||
      !['explicit', 'implicit', 'not_set'].includes(emailPermission) || !['Account', 'Contact'].includes(createSource))
      return this.defect(empty, 'invalid contact email, name, permission, or source');
    const payload: Document = {
      email_address: { address: emailAddress, permission_to_send: emailPermission }, create_source: createSource,
    };
    if (firstName) payload.first_name = firstName;
    if (lastName) payload.last_name = lastName;
    return this.create(call, { path: '/contacts', payload, empty, decode: contact, input, readBack: findContact,
      identify: value => value.contactId, subject: 'contact' });
  }
}

/** Search contacts by exact email or page through the contact collection. */
export class ListContactsOperation extends ReadOperation<models.ListContactsInput, models.ContactsPage> {
  protected readonly contract = definitions.ListContactsDefinition;
  protected readonly operation = 'listContacts';

  /** Bind the provider client. */
  constructor(client: ConstantContactClient) { super(client); }

  /** Search contacts by exact email or page through the contact collection. */
  override async invoke(call: Call, input: models.ListContactsInput): Promise<QueryAttempt<models.ContactsPage>> {
    const empty: models.ContactsPage = { contacts: [] };
    const { cursor = '', emailAddress: email = '', limit = 0 } = input;
    if (!range(limit, 500) || !bounded(cursor, 4096) || !bounded(email, 254))
      return this.defect(empty, 'invalid contact search input');
    return this.read(call, pathWith('/contacts', { cursor, email, limit }), 'listed', empty, contactsPage);
  }
}

/** Update selected contact name and company fields while preserving other core fields. */
export class UpdateContactOperation extends WriteOperation<models.UpdateContactInput, models.ContactMetadata> {
  protected readonly contract = definitions.UpdateContactDefinition;
  protected readonly operation = 'updateContact';

  /** Bind the provider client. */
  constructor(client: ConstantContactClient) { super(client); }

  /** Update selected contact name and company fields while preserving other core fields. */
  override async invoke(call: Call, input: models.UpdateContactInput): Promise<MutationAttempt<models.ContactMetadata>> {
    const empty: models.ContactMetadata = { contactId: '' };
    const fields = { first_name: input.firstName, last_name: input.lastName,
      company_name: input.companyName, job_title: input.jobTitle };
    const changes = Object.values(fields);
    if (!contactIDPattern.test(input.contactId) || !['Account', 'Contact'].includes(input.updateSource) ||
      changes.every(value => value == null) || changes.some(value => value != null && !bounded(value, 50)))
      return this.defect(empty, 'invalid contact ID, source, or changed fields');
    const path = '/contacts/' + input.contactId;
    const exchange = await this.client.request(call, 'GET', path);
    const failure = responseFailure(this.operation, exchange, true);
    if (failure) return this.outcome(empty, failure);
    if (exchange.status !== 200) return this.outcome(empty, rejected(exchange.status, true));
    let payload: Document;
    try { payload = contactUpdate(parseProviderJSON(exchange), input, fields); }
    catch { return this.outcome(empty, { branch: 'invalidResponse', kind: 'PROTOCOL', message: 'invalid contact core fields' }); }
    return this.write(call, { method: 'PUT', path, branch: 'updated', empty, statuses: [200], payload,
      decode: raw => {
        const updated = contact(raw);
        if (updated.contactId !== input.contactId) throw new Error('updated contact ID differs');
        return updated;
      },
    });
  }
}

/** Delete one contact and its list memberships by contact UUID. */
export class DeleteContactOperation extends WriteOperation<models.DeleteContactInput, models.DeleteContactOutput> {
  protected readonly contract = definitions.DeleteContactDefinition;
  protected readonly operation = 'deleteContact';

  /** Bind the provider client. */
  constructor(client: ConstantContactClient) { super(client); }

  /** Delete one contact and its list memberships by contact UUID. */
  override async invoke(call: Call, input: models.DeleteContactInput): Promise<MutationAttempt<models.DeleteContactOutput>> {
    const empty: models.DeleteContactOutput = { contactId: '' };
    if (!contactIDPattern.test(input.contactId)) return this.defect(empty, 'contact ID must be a UUID');
    return this.write(call, { method: 'DELETE', path: '/contacts/' + input.contactId, branch: 'deleted', empty,
      decode: () => ({ contactId: input.contactId }), statuses: [204] });
  }
}

/** Read one contact list by UUID. */
export class GetContactListOperation extends ReadOperation<models.GetContactListInput, models.ContactListMetadata> {
  protected readonly contract = definitions.GetContactListDefinition;
  protected readonly operation = 'getContactList';

  /** Bind the provider client. */
  constructor(client: ConstantContactClient) { super(client); }

  /** Read one contact list by UUID. */
  override async invoke(call: Call, input: models.GetContactListInput): Promise<QueryAttempt<models.ContactListMetadata>> {
    const empty: models.ContactListMetadata = { listId: '', name: '', favorite: false };
    if (!contactIDPattern.test(input.listId)) return this.defect(empty, 'list ID must be a UUID');
    return this.read(call, '/contact_lists/' + input.listId, 'found', empty, contactList);
  }
}

/** Read a bounded collection of contact lists, optionally by exact name. */
export class ListContactListsOperation extends ReadOperation<models.ListContactListsInput, models.ContactListsPage> {
  protected readonly contract = definitions.ListContactListsDefinition;
  protected readonly operation = 'listContactLists';

  /** Bind the provider client. */
  constructor(client: ConstantContactClient) { super(client); }

  /** Read a bounded collection of contact lists, optionally by exact name. */
  override async invoke(call: Call, input: models.ListContactListsInput): Promise<QueryAttempt<models.ContactListsPage>> {
    const empty: models.ContactListsPage = { lists: [] };
    const { limit = 0, name = '' } = input;
    if (!range(limit, 1000) || !bounded(name, 255)) return this.defect(empty, 'invalid list page input');
    return this.read(call, pathWith('/contact_lists', { limit, name }), 'listed', empty,
      raw => ({ lists: collection(raw, 'lists').map(contactList) }));
  }
}

/** Create one named contact list. */
export class CreateContactListOperation extends WriteOperation<models.CreateContactListInput, models.ContactListMetadata> {
  protected readonly contract = definitions.CreateContactListDefinition;
  protected readonly operation = 'createContactList';

  /** Bind the provider client. */
  constructor(client: ConstantContactClient) { super(client); }

  /** Create one named contact list. */
  override async invoke(call: Call, input: models.CreateContactListInput): Promise<MutationAttempt<models.ContactListMetadata>> {
    const empty: models.ContactListMetadata = { listId: '', name: '', favorite: false };
    if (!validList(input.name, input.description ?? '')) return this.defect(empty, 'invalid list name or description');
    return this.create(call, { path: '/contact_lists', payload: listPayload(input), empty, decode: contactList,
      input, readBack: findList, identify: value => value.listId, subject: 'list' });
  }
}

/** Replace the name, description, and favorite state of one list. */
export class UpdateContactListOperation extends WriteOperation<models.UpdateContactListInput, models.ContactListMetadata> {
  protected readonly contract = definitions.UpdateContactListDefinition;
  protected readonly operation = 'updateContactList';

  /** Bind the provider client. */
  constructor(client: ConstantContactClient) { super(client); }

  /** Replace the name, description, and favorite state of one list. */
  override async invoke(call: Call, input: models.UpdateContactListInput): Promise<MutationAttempt<models.ContactListMetadata>> {
    const empty: models.ContactListMetadata = { listId: '', name: '', favorite: false };
    if (!contactIDPattern.test(input.listId) || !validList(input.name, input.description))
      return this.defect(empty, 'invalid list ID, name, or description');
    return this.write(call, { method: 'PUT', path: '/contact_lists/' + input.listId, branch: 'updated', empty,
      decode: contactList, statuses: [200], payload: listPayload(input) });
  }
}

/** Request asynchronous deletion of one contact list. */
export class DeleteContactListOperation extends WriteOperation<models.DeleteContactListInput, models.DeleteContactListOutput> {
  protected readonly contract = definitions.DeleteContactListDefinition;
  protected readonly operation = 'deleteContactList';

  /** Bind the provider client. */
  constructor(client: ConstantContactClient) { super(client); }

  /** Request asynchronous deletion of one contact list. */
  override async invoke(call: Call, input: models.DeleteContactListInput): Promise<MutationAttempt<models.DeleteContactListOutput>> {
    const empty: models.DeleteContactListOutput = { listId: '', activityId: '' };
    if (!contactIDPattern.test(input.listId)) return this.defect(empty, 'list ID must be a UUID');
    return this.write(call, { method: 'DELETE', path: '/contact_lists/' + input.listId, branch: 'accepted', empty,
      decode: raw => ({ listId: input.listId, activityId: uuid(object(raw), 'activity_id') }), statuses: [200, 202] });
  }
}

async function recordRefusal(fence: ReturnType<typeof newFence>): Promise<boolean> {
  try { await fence.recordCanResend(); return true; } catch { return false; }
}

function rejected(status: number, allowNotFound: boolean, kind: Kind = status === 404 ? 'NOT_FOUND' : 'PROVIDER_REJECTION'): Outcome {
  return { branch: status === 404 && allowNotFound ? 'notFound' : 'providerRejected', kind,
    message: `Constant Contact rejected HTTP ${status}` };
}

function responseFailure(operation: string, exchange: Exchange, allowNotFound: boolean, write = false): Outcome | undefined {
  const { status, error, retryAfterMs: delay } = exchange;
  if (error === 'credential') return { branch: 'defect', kind: 'AUTHENTICATION', message: 'Constant Contact credentials are unavailable or invalid' };
  if (error === 'refresh') return { kind: 'AVAILABILITY', message: 'Constant Contact credentials could not be refreshed' };
  if (error === 'request') return { kind: 'TRANSPORT', message: 'Constant Contact request failed' };
  if (status === 429) return { kind: 'RATE_LIMIT', message: 'Constant Contact rate limited the request', delay };
  if (status === 408 || status >= 500 || (operation === 'listContacts' && status === 202))
    return { kind: 'AVAILABILITY', message: 'Constant Contact is temporarily unavailable', delay };
  if (operation === 'deleteContact') {
    if (status === 204) return undefined;
    if (definiteRefusal(exchange)) return rejected(status, true);
    return { kind: 'AVAILABILITY', message: 'contact deletion outcome is unknown', delay };
  }
  if (operation === 'listContacts' && status !== 200) return rejected(status, false, 'PROVIDER_REJECTION');
  if (write && (error === 'tooLarge' || (status >= 400 && !error && !definiteRefusal(exchange))))
    return { kind: 'AVAILABILITY', message: 'Constant Contact write outcome is unknown', delay };
  if (error === 'tooLarge')
    return { branch: 'invalidResponse', kind: 'RESPONSE_TOO_LARGE', message: 'Constant Contact response exceeded the configured limit' };
  if (error) return { kind: 'TRANSPORT', message: 'Constant Contact response was interrupted', delay: operation === 'listContacts' ? 0 : delay };
  return status >= 400 ? rejected(status, allowNotFound) : undefined;
}

function definiteRefusal(exchange: Exchange): boolean {
  if (exchange.error || ![400, 401, 403, 404, 411, 413, 414, 415, 422].includes(exchange.status)) return false;
  let fields: [string, unknown][];
  try { fields = Object.entries(object(parseProviderJSON(exchange))).map(([key, value]) => [key.toLowerCase(), value]); }
  catch { return false; }
  if (fields.some(([key]) => key.endsWith('id') || ['contacts', 'lists', 'segments'].includes(key))) return false;
  return fields.some(([key, value]) => key.startsWith('error') && value !== null && value !== '' &&
    (typeof value !== 'object' || Object.keys(value).length > 0));
}

function pathWith(base: string, parameters: Record<string, string | number>): string {
  const query = new URLSearchParams(Object.entries(parameters).filter(([, value]) => value !== 0 && value !== '')
    .map(([key, value]) => [key, String(value)]));
  query.sort();
  const encoded = query.toString().replaceAll('*', '%2A').replaceAll('%7E', '~');
  return encoded ? base + '?' + encoded : base;
}

function parseProviderJSON(exchange: Exchange): unknown {
  return models.parseJSONNumberTokens(Buffer.from(exchange.body).toString('utf8'));
}

function bounded(value: string, limit: number): boolean {
  return Buffer.byteLength(value) <= limit && !/[\r\n]/.test(value);
}

function range(value: number, maximum: number): boolean {
  return Number.isInteger(value) && value >= 0 && value <= maximum;
}

function validEmail(value: string): boolean {
  if (Buffer.byteLength(value) > 80 || /[\uD800-\uDFFF]/u.test(value)) return false;
  const separator = value.indexOf('@');
  if (separator < 1 || !emailAtom(value.slice(0, separator))) return false;
  const domain = value.slice(separator + 1);
  if (domain.startsWith('[') && domain.endsWith(']')) {
    const literal = domain.slice(1, -1);
    return !literal.includes('%') && isIP(literal) !== 0;
  }
  return emailAtom(domain);
}

function emailAtom(value: string): boolean {
  const excluded = '()<>[]:;@\\,"';
  return value.length > 0 && !value.startsWith('.') && !value.endsWith('.') && !value.includes('..') &&
    [...value].every(character => character.charCodeAt(0) >= 128 ||
      (character >= '!' && character <= '~' && !excluded.includes(character)));
}


function integerValue(value: models.SignedInteger): bigint {
  return BigInt(typeof value === 'number' ? value : value.rawJSON);
}

function segmentID(value: unknown): string {
  try {
    const integer = models.decodeSignedInteger(value);
    const signed = integerValue(integer);
    return signed > 0n ? signed.toString() : '';
  } catch { return ''; }
}

function validList(name: string, description: string): boolean {
  return !!name.trim() && Buffer.byteLength(name) <= 255 && Buffer.byteLength(description) <= 255;
}

function validSegment(name: string, criteria: string): boolean {
  if (!name.trim() || Buffer.byteLength(name) > 255 || Buffer.byteLength(criteria) > 16_384) return false;
  try { return Object.keys(object(JSON.parse(criteria) as unknown)).length > 0; } catch { return false; }
}

function object(value: unknown): Document {
  if (value === null || typeof value !== 'object' || Array.isArray(value) ||
    (JSON as typeof JSON & { isRawJSON(value: unknown): boolean }).isRawJSON(value))
    throw new Error('expected provider object');
  return value as Document;
}

function text(wire: Document, key: string): string {
  const value = wire[key];
  if (value === null || value === undefined) return '';
  if (typeof value !== 'string') throw new Error(`expected text field ${key}`);
  return value;
}

function integer(wire: Document, key: string): models.SignedInteger {
  return models.decodeSignedInteger(wire[key] ?? 0);
}

function smallInteger(wire: Document, key: string): number {
  const value = integer(wire, key);
  if (typeof value !== 'number') throw new Error(`unsafe integer field ${key}`);
  return value;
}

function uuid(wire: Document, key: string): string {
  const value = text(wire, key);
  if (!contactIDPattern.test(value)) throw new Error(`expected UUID field ${key}`);
  return value;
}

function collection(raw: unknown, key: string): unknown[] {
  const items = object(raw)[key];
  if (!Array.isArray(items)) throw new Error(`expected collection ${key}`);
  return items;
}

function cursor(raw: unknown, key: 'cursor' | 'next'): string {
  const links = object(raw)._links;
  if (links == null) return '';
  const next = object(links).next;
  const href = next == null ? '' : text(object(next), 'href');
  if (!href) return '';
  const matched = /^((?:[A-Za-z][A-Za-z0-9+.-]*:)?)(?:(\/\/[^/?#]*))?([^?#]*)(?:\?([^#]*))?/.exec(href);
  if (!matched || [...href].some(character => character.charCodeAt(0) < 32 || character.charCodeAt(0) === 127) || /%(?![A-Fa-f0-9]{2})/u.test(matched[3] ?? ''))
    throw new Error('invalid page link');
  const [, scheme, authority, pathname = '', query = ''] = matched;
  const value = new URLSearchParams(query).get(key);
  if (!value || (key === 'cursor' && (authority || !decodeURI(pathname).endsWith('/contacts'))) ||
    (key === 'next' && (scheme || !bounded(value, 4096))))
    throw new Error('invalid page cursor');
  return value;
}

function segment(raw: unknown): models.SegmentMetadata {
  const wire = object(raw);
  const id = integer(wire, 'segment_id');
  const name = text(wire, 'name');
  const criteria = text(wire, 'segment_criteria');
  if (!segmentID(id) || !name.trim()) throw new Error('invalid segment');
  return { segmentId: id, name, ...(criteria ? { segmentCriteria: criteria } : {}) };
}

function fullSegment(raw: unknown): models.SegmentMetadata {
  const value = segment(raw);
  if (!validSegment(value.name, value.segmentCriteria ?? '')) throw new Error('invalid segment criteria');
  return value;
}

function segmentsPage(raw: unknown): models.SegmentsPage {
  const nextCursor = cursor(raw, 'next');
  return { segments: collection(raw, 'segments').map(segment), ...(nextCursor ? { nextCursor } : {}) };
}

function contact(raw: unknown): models.ContactMetadata {
  const value = decodeContactDocument(raw);
  if (!value) throw new Error('invalid contact');
  return value;
}

function contactsPage(raw: unknown): models.ContactsPage {
  const nextCursor = cursor(raw, 'cursor');
  return { contacts: collection(raw, 'contacts').map(contact), ...(nextCursor ? { nextCursor } : {}) };
}

function contactList(raw: unknown): models.ContactListMetadata {
  const wire = object(raw);
  const name = text(wire, 'name');
  const description = text(wire, 'description');
  const favorite = wire.favorite ?? false;
  if (!name.trim() || typeof favorite !== 'boolean') throw new Error('invalid contact list');
  return { listId: uuid(wire, 'list_id'), name, favorite, ...(description ? { description } : {}) };
}

function activity(raw: unknown): models.ActivityMetadata {
  const wire = object(raw);
  const state = text(wire, 'state');
  const percentDone = smallInteger(wire, 'percent_done');
  const status = wire.status == null ? {} : object(wire.status);
  const itemsTotalCount = integer(status, 'items_total_count');
  const itemsCompletedCount = integer(status, 'items_completed_count');
  if (!state.trim() || !range(percentDone, 100) || integerValue(itemsTotalCount) < 0 || integerValue(itemsCompletedCount) < 0)
    throw new Error('invalid activity');
  return { activityId: uuid(wire, 'activity_id'), state, percentDone,
    ...(itemsTotalCount ? { itemsTotalCount } : {}), ...(itemsCompletedCount ? { itemsCompletedCount } : {}) };
}

function contactUpdate(raw: unknown, input: models.UpdateContactInput, fields: Record<string, string | null | undefined>): Document {
  const wire = object(raw);
  if (text(wire, 'contact_id') !== input.contactId) throw new Error('contact ID differs');
  const payload: Document = { update_source: input.updateSource };
  for (const [key, replacement] of Object.entries(fields)) {
    const current = text(wire, key);
    payload[key] = replacement ?? current;
  }
  if (wire.email_address != null) {
    const email = object(wire.email_address);
    const address = text(email, 'address');
    const permission = text(email, 'permission_to_send');
    if (!address || !permission) throw new Error('invalid email channel');
    payload.email_address = { address, permission_to_send: permission };
  }
  for (const key of ['birthday_month', 'birthday_day']) {
    if (wire[key] != null) payload[key] = integer(wire, key);
  }
  const anniversary = text(wire, 'anniversary');
  if (anniversary) payload.anniversary = anniversary;
  return payload;
}

function segmentPayload(input: models.CreateSegmentInput | models.UpdateSegmentInput): Document {
  return { name: input.name, segment_criteria: input.segmentCriteria };
}

function listPayload(input: models.CreateContactListInput | models.UpdateContactListInput): Document {
  return { name: input.name, description: input.description ?? '', favorite: input.favorite };
}

async function readBack(client: ConstantContactClient, call: Call, path: string): Promise<unknown> {
  const exchange = await client.request(call, 'GET', path);
  if (exchange.error || exchange.status === 429 || exchange.status >= 500) throw new Error('provider read-back unavailable');
  return exchange.status === 200 ? parseProviderJSON(exchange) : undefined;
}

async function findContact(client: ConstantContactClient, call: Call, input: models.CreateContactInput): Promise<models.ContactMetadata | undefined> {
  const raw = await readBack(client, call, pathWith('/contacts', { email: input.emailAddress }));
  if (raw === undefined) return undefined;
  for (const item of collection(raw, 'contacts')) {
    const found = contact(item);
    if (found.emailAddress?.toLowerCase() === input.emailAddress.toLowerCase() &&
      (found.firstName ?? '') === (input.firstName ?? '') && (found.lastName ?? '') === (input.lastName ?? '') &&
      found.emailPermission === input.emailPermission) return found;
  }
  return undefined;
}

async function findList(client: ConstantContactClient, call: Call, input: models.CreateContactListInput): Promise<models.ContactListMetadata | undefined> {
  const raw = await readBack(client, call, pathWith('/contact_lists', { name: input.name }));
  if (raw === undefined) return undefined;
  for (const item of collection(raw, 'lists')) {
    const list = contactList(item);
    if (list.name === input.name && (list.description ?? '') === (input.description ?? '') && list.favorite === input.favorite)
      return list;
  }
  return undefined;
}

async function findSegment(client: ConstantContactClient, call: Call, input: models.CreateSegmentInput): Promise<models.SegmentMetadata | undefined> {
  const raw = await readBack(client, call, '/segments?limit=1000');
  if (raw === undefined) return undefined;
  const candidate = segmentsPage(raw).segments?.find(value => value.name === input.name);
  if (!candidate) return undefined;
  const details = fullSegment(await readBack(client, call, '/segments/' + segmentID(candidate.segmentId)));
  return details.segmentCriteria === input.segmentCriteria ? details : undefined;
}
