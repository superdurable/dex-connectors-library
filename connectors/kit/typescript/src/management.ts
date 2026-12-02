// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { isIP } from 'node:net';
import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type Query,
  type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence } from '@superdurable/connectors-sdk/singledispatch';
import {
  exactProviderID, kitObject, optionalFlag, pageQuery, pageSize, parseProviderJSON, positiveID,
  readPage, readSubscriber, readSubscribersPage, requiredText, type Exchange, type KitClient,
} from './client.js';
import * as contracts from './generated/definitions.js';
import type * as models from './generated/models.js';

type Kind = Failure['kind'];
type Decode<T> = (value: unknown) => T;
const refusals = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const emptySubscriber = (): models.SubscriberMetadata => ({ id: 0, emailAddress: '', firstName: '', state: '' });

abstract class KitQuery<Input, Output> implements Query<Input, Output> {
  protected abstract readonly contract: QueryDefinition;
  /** Bind the provider client. */
  constructor(protected readonly client: KitClient) {}
  /** Return the generated Query contract. */
  definition(): QueryDefinition { return this.contract; }
  /** Run the Query against Kit. */
  abstract invoke(call: Call, input: Input): Promise<QueryAttempt<Output>>;
}

abstract class KitMutation<Input, Output> implements Mutation<Input, Output> {
  protected abstract readonly contract: MutationDefinition;
  /** Bind the provider client. */
  constructor(protected readonly client: KitClient) {}
  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return this.contract; }
  /** Return the same Dex invocation ID on every attempt. */
  idempotencyKey(callID: string): string { return callID; }
  /** Run the Mutation against Kit. */
  abstract invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;
}

/** Create or update a subscriber by email. */
export class UpsertSubscriberOperation extends KitMutation<models.UpsertSubscriberInput, models.SubscriberMetadata> {
  protected readonly contract = contracts.UpsertSubscriberDefinition;
  /** Validate and write the subscriber, returning only metadata. */
  async invoke(call: Call, input: models.UpsertSubscriberInput): Promise<MutationAttempt<models.SubscriberMetadata>> {
    const empty = emptySubscriber();
    if (!validEmail(input.emailAddress) || !isUTF8(input.firstName) || Buffer.byteLength(input.firstName) > 255)
      return mutationDefect(call, empty, 'valid email and bounded first name are required');
    const payload = { email_address: input.emailAddress, first_name: input.firstName };
    return write(this.client, call, 'POST', '/subscribers', 'upserted', empty, readSubscriber, { payload });
  }
}

/** Create or reuse a Kit tag. */
export class CreateTagOperation extends KitMutation<models.CreateTagInput, models.TagMetadata> {
  protected readonly contract = contracts.CreateTagDefinition;
  /** Return the tag accepted by Kit. */
  async invoke(call: Call, input: models.CreateTagInput): Promise<MutationAttempt<models.TagMetadata>> {
    const empty = { id: 0, name: '' };
    if (!boundedLabel(input.name)) return mutationDefect(call, empty, 'bounded tag name is required');
    return write<models.TagMetadata>(this.client, call, 'POST', '/tags', 'created', empty,
      value => tag(kitObject(value).tag), { payload: { name: input.name } });
  }
}

/** Apply a tag to an existing subscriber. */
export class TagSubscriberOperation extends KitMutation<models.TagSubscriberInput, models.SubscriberMetadata> {
  protected readonly contract = contracts.TagSubscriberDefinition;
  /** Return the subscriber identified by Kit. */
  async invoke(call: Call, input: models.TagSubscriberInput): Promise<MutationAttempt<models.SubscriberMetadata>> {
    const empty = emptySubscriber();
    const tagID = positiveID(input.tagId);
    const subscriberID = positiveID(input.subscriberId);
    if (!tagID || !subscriberID) return mutationDefect(call, empty, 'positive tag and subscriber IDs are required');
    const path = `/tags/${tagID}/subscribers/${subscriberID}`;
    return write(this.client, call, 'POST', path, 'tagged', empty, readSubscriber, { hasNotFound: true });
  }
}

/** Remove a tag from an existing subscriber. */
export class RemoveTagFromSubscriberOperation extends KitMutation<models.TagSubscriberInput, models.TagRemoval> {
  protected readonly contract = contracts.RemoveTagFromSubscriberDefinition;
  /** Return the tag and subscriber IDs when Kit acknowledges removal. */
  async invoke(call: Call, input: models.TagSubscriberInput): Promise<MutationAttempt<models.TagRemoval>> {
    const empty = { tagId: 0, subscriberId: 0, removed: false };
    const tagID = positiveID(input.tagId);
    const subscriberID = positiveID(input.subscriberId);
    if (!tagID || !subscriberID) return mutationDefect(call, empty, 'positive tag and subscriber IDs are required');
    const path = `/tags/${tagID}/subscribers/${subscriberID}`;
    return deleteResource<models.TagRemoval>(this.client, call, path, 'removed', empty,
      { tagId: input.tagId, subscriberId: input.subscriberId, removed: true },
      'Kit tag-removal response did not confirm the result');
  }
}

/** Create or reuse a subscriber custom field. */
export class CreateCustomFieldOperation extends KitMutation<models.CreateCustomFieldInput, models.CustomFieldMetadata> {
  protected readonly contract = contracts.CreateCustomFieldDefinition;
  /** Return the custom field accepted by Kit. */
  async invoke(call: Call, input: models.CreateCustomFieldInput): Promise<MutationAttempt<models.CustomFieldMetadata>> {
    const empty: models.CustomFieldMetadata = { id: 0, name: '', key: '', label: '' };
    if (!boundedLabel(input.label)) return mutationDefect(call, empty, 'bounded field label is required');
    return write(this.client, call, 'POST', '/custom_fields', 'created', empty, readCustomField,
      { payload: { label: input.label } });
  }
}

/** Replace the label on an existing custom field. */
export class UpdateCustomFieldOperation extends KitMutation<models.UpdateCustomFieldInput, models.CustomFieldMetadata> {
  protected readonly contract = contracts.UpdateCustomFieldDefinition;
  /** Return the field accepted by Kit. */
  async invoke(call: Call, input: models.UpdateCustomFieldInput): Promise<MutationAttempt<models.CustomFieldMetadata>> {
    const empty: models.CustomFieldMetadata = { id: 0, name: '', key: '', label: '' };
    const id = positiveID(input.customFieldId);
    if (!id || !boundedLabel(input.label))
      return mutationDefect(call, empty, 'positive field ID and bounded label are required');
    return write(this.client, call, 'PUT', `/custom_fields/${id}`, 'updated', empty, readCustomField,
      { payload: { label: input.label }, hasNotFound: true });
  }
}

/** Delete a custom field by Kit ID. */
export class DeleteCustomFieldOperation extends KitMutation<models.CustomFieldIDInput, models.CustomFieldDeletion> {
  protected readonly contract = contracts.DeleteCustomFieldDefinition;
  /** Return the field ID when Kit acknowledges deletion. */
  async invoke(call: Call, input: models.CustomFieldIDInput): Promise<MutationAttempt<models.CustomFieldDeletion>> {
    const empty = { customFieldId: 0, deleted: false };
    const id = positiveID(input.customFieldId);
    if (!id) return mutationDefect(call, empty, 'field ID must be positive');
    return deleteResource<models.CustomFieldDeletion>(this.client, call, `/custom_fields/${id}`, 'deleted', empty,
      { customFieldId: input.customFieldId, deleted: true }, 'Kit deletion response did not confirm the result');
  }
}

/** Attach a subscriber to a Kit form with its signup referrer. */
export class AddSubscriberToFormOperation extends KitMutation<models.AddSubscriberToFormInput, models.SubscriberMetadata> {
  protected readonly contract = contracts.AddSubscriberToFormDefinition;
  /** Return the acknowledged subscriber. */
  async invoke(call: Call, input: models.AddSubscriberToFormInput): Promise<MutationAttempt<models.SubscriberMetadata>> {
    const empty = emptySubscriber();
    const formID = positiveID(input.formId);
    const subscriberID = positiveID(input.subscriberId);
    if (!formID || !subscriberID || !validReferrer(input.referrer))
      return mutationDefect(call, empty, 'positive IDs and an absolute HTTP(S) referrer are required');
    const path = `/forms/${formID}/subscribers/${subscriberID}`;
    return write(this.client, call, 'POST', path, 'added', empty, readSubscriber,
      { payload: { referrer: input.referrer }, hasNotFound: true });
  }
}

/** Enroll a subscriber with a bounded number of sends. */
export class AddSubscriberToSequenceOperation extends KitMutation<models.AddSubscriberToSequenceInput, models.SubscriberMetadata> {
  protected readonly contract = contracts.AddSubscriberToSequenceDefinition;
  /** Return the acknowledged subscriber or an uncertain result after ambiguous sends. */
  async invoke(call: Call, input: models.AddSubscriberToSequenceInput): Promise<MutationAttempt<models.SubscriberMetadata>> {
    const sequenceID = positiveID(input.sequenceId);
    const subscriberID = positiveID(input.subscriberId);
    if (!sequenceID || !subscriberID)
      return mutationDefect(call, emptySubscriber(), 'positive sequence and subscriber IDs are required');
    return enroll(this.client, call, this.contract, `/sequences/${sequenceID}/subscribers/${subscriberID}`);
  }
}

/** List one cursor page of tag IDs and names. */
export class ListTagsOperation extends KitQuery<models.ListTagsInput, models.TagsPage> {
  protected readonly contract = contracts.ListTagsDefinition;
  /** Return the page and continuation cursor. */
  async invoke(call: Call, input: models.ListTagsInput): Promise<QueryAttempt<models.TagsPage>> {
    const empty: models.TagsPage = { tags: [], nextCursor: '' };
    return queryPage(this.client, call, '/tags', input.after ?? '', input.perPage ?? 0, empty, value => {
      const { items, nextCursor } = readPage(value, 'tags', tag);
      return { tags: items, nextCursor };
    });
  }
}

/** List one cursor page of subscriber custom fields. */
export class ListCustomFieldsOperation extends KitQuery<models.ListCustomFieldsInput, models.CustomFieldsPage> {
  protected readonly contract = contracts.ListCustomFieldsDefinition;
  /** Return the page and continuation cursor. */
  async invoke(call: Call, input: models.ListCustomFieldsInput): Promise<QueryAttempt<models.CustomFieldsPage>> {
    const empty: models.CustomFieldsPage = { customFields: [], nextCursor: '' };
    return queryPage(this.client, call, '/custom_fields', input.after ?? '', input.perPage ?? 0, empty, value => {
      const { items, nextCursor } = readPage(value, 'custom_fields', customField);
      return { customFields: items, nextCursor };
    });
  }
}

/** List one cursor page of Kit forms and landing pages. */
export class ListFormsOperation extends KitQuery<models.ListFormsInput, models.FormsPage> {
  protected readonly contract = contracts.ListFormsDefinition;
  /** Return the page and continuation cursor. */
  async invoke(call: Call, input: models.ListFormsInput): Promise<QueryAttempt<models.FormsPage>> {
    const empty: models.FormsPage = { forms: [], nextCursor: '' };
    return queryPage(this.client, call, '/forms', input.after ?? '', input.perPage ?? 0, empty, value => {
      const { items, nextCursor } = readPage(value, 'forms', form);
      return { forms: items, nextCursor };
    });
  }
}

/** List one cursor page of a form's subscribers. */
export class ListFormSubscribersOperation extends KitQuery<models.ListFormSubscribersInput, models.SubscribersPage> {
  protected readonly contract = contracts.ListFormSubscribersDefinition;
  /** Return the page and continuation cursor. */
  async invoke(call: Call, input: models.ListFormSubscribersInput): Promise<QueryAttempt<models.SubscribersPage>> {
    const empty: models.SubscribersPage = { subscribers: [], hasNextPage: false, nextCursor: '', perPage: 0 };
    const id = positiveID(input.formId);
    if (!id) return queryDefect(call, empty, 'form ID, cursor, or perPage is invalid');
    const path = `/forms/${id}/subscribers`;
    return queryPage(this.client, call, path, input.after ?? '', input.perPage ?? 0, empty, readSubscribersPage, true, true);
  }
}

/** List one cursor page of Kit email sequences. */
export class ListSequencesOperation extends KitQuery<models.ListSequencesInput, models.SequencesPage> {
  protected readonly contract = contracts.ListSequencesDefinition;
  /** Return the page and continuation cursor. */
  async invoke(call: Call, input: models.ListSequencesInput): Promise<QueryAttempt<models.SequencesPage>> {
    const empty: models.SequencesPage = { sequences: [], nextCursor: '' };
    return queryPage(this.client, call, '/sequences', input.after ?? '', input.perPage ?? 0, empty, value => {
      const { items, nextCursor } = readPage(value, 'sequences', sequence);
      return { sequences: items, nextCursor };
    });
  }
}

/** List one cursor page of a sequence's subscribers. */
export class ListSequenceSubscribersOperation extends KitQuery<models.ListSequenceSubscribersInput, models.SubscribersPage> {
  protected readonly contract = contracts.ListSequenceSubscribersDefinition;
  /** Return the page and continuation cursor. */
  async invoke(call: Call, input: models.ListSequenceSubscribersInput): Promise<QueryAttempt<models.SubscribersPage>> {
    const empty: models.SubscribersPage = { subscribers: [], hasNextPage: false, nextCursor: '', perPage: 0 };
    const id = positiveID(input.sequenceId);
    if (!id) return queryDefect(call, empty, 'sequence ID, cursor, or perPage is invalid');
    const path = `/sequences/${id}/subscribers`;
    return queryPage(this.client, call, path, input.after ?? '', input.perPage ?? 0, empty, readSubscribersPage, true, false);
  }
}

/** List one cursor page of subscribers who have a tag. */
export class ListTagSubscribersOperation extends KitQuery<models.ListTagSubscribersInput, models.SubscribersPage> {
  protected readonly contract = contracts.ListTagSubscribersDefinition;
  /** Return the page and continuation cursor. */
  async invoke(call: Call, input: models.ListTagSubscribersInput): Promise<QueryAttempt<models.SubscribersPage>> {
    const empty: models.SubscribersPage = { subscribers: [], hasNextPage: false, nextCursor: '', perPage: 0 };
    const id = positiveID(input.tagId);
    if (!id) return queryDefect(call, empty, 'tag ID, cursor, or perPage is invalid');
    const path = `/tags/${id}/subscribers`;
    return queryPage(this.client, call, path, input.after ?? '', input.perPage ?? 0, empty, readSubscribersPage, true, true);
  }
}

async function queryPage<T>(client: KitClient, call: Call, path: string, after: string, requested: models.SignedInteger,
  empty: T, decode: (value: unknown, perPage: number) => T, hasNotFound = false, slim = false): Promise<QueryAttempt<T>> {
  const size = pageSize(after, requested);
  if (size === undefined) return queryDefect(call, empty, 'cursor or perPage is invalid');
  const result = await client.exchange(call, call.operation.operationId, path + '?' + pageQuery(after, size, slim), hasNotFound);
  if (result.retry) return newQueryRetry(result.failure!, result.retryAfterMs);
  if (result.failure) return newQueryBranch(result.branch!, empty, {}, result.failure);
  try { return newQueryBranch('listed', decode(parseProviderJSON(result.body!), size)); }
  catch { return newQueryBranch('invalidResponse', empty, {}, failure(call, 'PROTOCOL', 'Kit returned invalid JSON')); }
}

interface WriteOptions {
  payload?: Record<string, string>;
  hasNotFound?: boolean;
}

async function write<T>(client: KitClient, call: Call, method: 'POST' | 'PUT', path: string, branch: string,
  empty: T, decode: Decode<T>, options: WriteOptions = {}): Promise<MutationAttempt<T>> {
  const result = await client.request(call, method, path,
    options.payload === undefined ? undefined : JSON.stringify(options.payload));
  const handled = classifyWrite(call, result, empty, options.hasNotFound ?? false);
  if (handled !== undefined) return handled;
  if (result.status !== 200 && result.status !== 201)
    return retry(call, 'TRANSPORT', 'Kit write outcome is unknown', result.retryAfterMs);
  try { return newMutationBranch(branch, decode(parseProviderJSON(result.body))); }
  catch { return retry(call, 'PROTOCOL', 'Kit write response did not confirm the result'); }
}

async function deleteResource<T>(client: KitClient, call: Call, path: string, branch: string, empty: T, value: NoInfer<T>,
  message: string): Promise<MutationAttempt<T>> {
  const result = await client.request(call, 'DELETE', path);
  const handled = classifyWrite(call, result, empty, true);
  if (handled !== undefined) return handled;
  if (result.status !== 204) return retry(call, 'PROTOCOL', message, result.retryAfterMs);
  return newMutationBranch(branch, value);
}

function classifyWrite<T>(call: Call, result: Exchange, empty: T, hasNotFound: boolean): MutationAttempt<T> | undefined {
  if (result.error === 'credential') return mutationBranch(call, empty, 'defect', 'AUTHENTICATION', 'Kit credentials are unavailable');
  if (result.error === 'request') return retry(call, 'TRANSPORT', 'Kit request failed');
  if (result.status === 429) return retry(call, 'RATE_LIMIT', 'Kit rate limited the request', result.retryAfterMs);
  if (result.status === 408 || result.status >= 500)
    return retry(call, 'AVAILABILITY', 'Kit temporarily unavailable', result.retryAfterMs);
  if (result.status >= 400) {
    if (!definiteRefusal(result)) return retry(call, 'TRANSPORT', 'Kit write outcome is unknown', result.retryAfterMs);
    if (result.status === 404 && hasNotFound)
      return mutationBranch(call, empty, 'notFound', 'NOT_FOUND', 'Kit did not find the resource');
    return mutationBranch(call, empty, 'providerRejected', 'PROVIDER_REJECTION', `Kit rejected HTTP ${result.status}`);
  }
  if (result.error === 'tooLarge') return retry(call, 'RESPONSE_TOO_LARGE', 'Kit write response exceeded configured limit');
  if (result.error === 'echoedCredential') return retry(call, 'PROTOCOL', 'Kit write response did not confirm the result');
  if (result.error) return retry(call, 'TRANSPORT', 'Kit response was interrupted');
  return undefined;
}

async function enroll(client: KitClient, call: Call, contract: MutationDefinition,
  path: string): Promise<MutationAttempt<models.SubscriberMetadata>> {
  const empty = emptySubscriber();
  const maxSends = call.maxSendsOverride ?? definitionMaxSends(contract);
  let fence: ReturnType<typeof newFence>;
  try { fence = newFence(call, contract.stepDefaults.executeMethodTimeoutMs!, { maxSends }); }
  catch { return mutationBranch(call, empty, 'defect', 'LOCAL_DEFECT', 'sequence dispatch fence could not be constructed'); }
  const decision = await fence.decide();
  const earlier = 'an earlier sequence enrollment may have succeeded';
  if (decision.kind === 'failClosed') return retry(call, 'TRANSPORT', earlier);
  if (decision.kind === 'readBackRequired') return uncertain(call, 'TRANSPORT', earlier);
  const priorSends = decision.priorSendUpperBound ?? 0;
  const canResend = priorSends + 1 < maxSends;

  let result: Exchange;
  try { result = await fence.dispatch(signal => client.request(call, 'POST', path, '{}', signal)); }
  catch (error) {
    if (error instanceof CheckpointError || error instanceof InsufficientTimeError || error instanceof DispatchNotAllowedError)
      return retry(call, 'AVAILABILITY', 'sequence dispatch could not start');
    return unknownEnrollment(call, canResend, 'TRANSPORT');
  }
  if (result.error === 'credential') {
    if (priorSends) return uncertain(call, 'AUTHENTICATION', 'earlier sequence enrollment may have succeeded');
    return mutationBranch(call, empty, 'defect', 'AUTHENTICATION', 'Kit credentials are unavailable');
  }
  if (result.status === 429 || result.status === 503) {
    try { await fence.recordCanResend(); }
    catch { return retry(call, 'AVAILABILITY', 'retry checkpoint failed'); }
    return retry(call, 'AVAILABILITY', 'Kit did not process sequence enrollment', result.retryAfterMs);
  }
  if (result.error || result.status === 408 || result.status >= 500)
    return unknownEnrollment(call, canResend, 'TRANSPORT', result.retryAfterMs);
  if (result.status !== 200 && result.status !== 201) {
    if (!definiteRefusal(result)) return unknownEnrollment(call, canResend, 'TRANSPORT', result.retryAfterMs);
    const isMissing = result.status === 404;
    const kind = isMissing ? 'NOT_FOUND' : 'PROVIDER_REJECTION';
    if (priorSends) return uncertain(call, kind, 'earlier enrollment may have succeeded');
    try { await fence.recordCanResend(); }
    catch { return retry(call, 'AVAILABILITY', 'rejection checkpoint failed'); }
    const message = isMissing ? 'Kit did not find the sequence or subscriber' : 'Kit rejected sequence enrollment';
    return mutationBranch(call, empty, isMissing ? 'notFound' : 'providerRejected', kind, message);
  }
  try { return newMutationBranch('added', readSubscriber(parseProviderJSON(result.body))); }
  catch { return unknownEnrollment(call, canResend, 'PROTOCOL'); }
}

function unknownEnrollment(call: Call, canResend: boolean, kind: Kind, delay = 0): MutationAttempt<models.SubscriberMetadata> {
  const message = kind === 'PROTOCOL' ? 'sequence enrollment cannot be confirmed' : 'sequence enrollment outcome is unknown';
  return canResend ? retry(call, kind, message, delay) : uncertain(call, kind, message);
}

function uncertain(call: Call, kind: Kind, message: string): MutationAttempt<models.SubscriberMetadata> {
  return newMutationUncertain(emptySubscriber(), failure(call, kind, message));
}

function definiteRefusal(result: Exchange): boolean {
  if (!refusals.has(result.status)) return false;
  const isEmptyObject = (value: unknown) => typeof value === 'object' && value !== null && !Array.isArray(value)
    && Object.keys(value).length === 0;
  try {
    const response = kitObject(parseProviderJSON(result.body));
    return response.success !== true && response.accepted !== true &&
      ['id', 'content', 'data'].every(key => response[key] == null || isEmptyObject(response[key])) &&
      ['error', 'errors', 'message'].some(key => {
        const value = response[key];
        return value != null && value !== '' && !(Array.isArray(value) && value.length === 0) && !isEmptyObject(value);
      });
  } catch { return false; }
}

function tag(value: unknown): models.TagMetadata {
  const item = kitObject(value);
  return { id: exactProviderID(item.id), name: requiredText(item.name) };
}

function readCustomField(value: unknown): models.CustomFieldMetadata { return customField(kitObject(value).custom_field); }

function customField(value: unknown): models.CustomFieldMetadata {
  const item = kitObject(value);
  return { id: exactProviderID(item.id), name: requiredText(item.name),
    key: requiredText(item.key), label: requiredText(item.label) };
}

function form(value: unknown): models.FormMetadata {
  const item = kitObject(value);
  const type = requiredText(item.type);
  if (type !== 'embed' && type !== 'hosted') throw new TypeError('Kit form type is invalid');
  return { id: exactProviderID(item.id), name: requiredText(item.name), type };
}

function sequence(value: unknown): models.SequenceMetadata {
  const item = kitObject(value);
  return { id: exactProviderID(item.id), name: requiredText(item.name),
    active: optionalFlag(item.active), repeat: optionalFlag(item.repeat) };
}

function isUTF8(value: string): boolean { return !/[\uD800-\uDFFF]/u.test(value); }

function boundedLabel(value: string): boolean {
  return Boolean(value.trim()) && isUTF8(value) && Buffer.byteLength(value) <= 255;
}

function validEmail(value: string): boolean {
  if (!isUTF8(value) || Buffer.byteLength(value) > 320) return false;
  const [local, domain, extra] = value.split('@');
  if (!local || !domain || extra !== undefined || !emailAtom(local)) return false;
  if (domain.startsWith('[') && domain.endsWith(']')) return !domain.includes('%') && isIP(domain.slice(1, -1)) > 0;
  return emailAtom(domain);
}

function emailAtom(part: string): boolean {
  return !part.startsWith('.') && !part.endsWith('.') && !part.includes('..') && [...part].every(character => {
    const code = character.charCodeAt(0);
    return code > 32 && code !== 127 && !'()<>@,;:\\"[]'.includes(character);
  });
}

function validReferrer(value: string): boolean {
  if (!isUTF8(value) || Buffer.byteLength(value) > 2048 ||
    [...value].some(character => character.charCodeAt(0) < 32 || character.charCodeAt(0) === 127)) return false;
  const match = /^https?:\/\/([^/?#]+)([^?#]*)(?:\?[^#]*)?(?:#(.*))?$/i.exec(value);
  if (!match) return false;
  const [, authority = '', path = '', fragment = ''] = match;
  return /^(?:\[[^[\]]+\]|[^:[\]@ <>\\^`"{}|]*)(?::[0-9]*)?$/.test(authority) &&
    !/%(?![A-Fa-f0-9]{2})/.test(authority + '/' + path + '#' + fragment);
}


function failure(call: Call, kind: Kind, message: string): Failure {
  return { provider: 'kit', operation: call.operation.operationId, kind, message };
}

function queryDefect<T>(call: Call, empty: T, message: string): QueryAttempt<T> {
  return newQueryBranch('defect', empty, {}, failure(call, 'VALIDATION', message));
}

function mutationDefect<T>(call: Call, empty: T, message: string): MutationAttempt<T> {
  return mutationBranch(call, empty, 'defect', 'VALIDATION', message);
}

function mutationBranch<T>(call: Call, empty: T, branch: string, kind: Kind, message: string): MutationAttempt<T> {
  return newMutationBranch(branch, empty, {}, failure(call, kind, message));
}

function retry<T>(call: Call, kind: Kind, message: string, delay = 0): MutationAttempt<T> {
  return newMutationRetry(failure(call, kind, message), delay);
}
