// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence } from '@superdurable/connectors-sdk/singledispatch';
import {
  brevoFailure, isPlainEmail, isRetryableStatus, rejectionFailureKind, type BrevoClient, type BrevoResponse,
} from './client.js';
import { escapeContactEmailPath } from './operations.js';
import * as definitions from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens } from './generated/models.js';
import type * as models from './generated/models.js';

type RecordValue = Record<string, unknown>;
const attributeCategories = ['normal', 'transactional', 'category', 'calculated', 'global'];
const emptyContactWrite: models.ContactWriteResult = { email: '', created: false };
const emptyAttribute: models.AttributeChangeResult = { category: '', name: '' };
const emptySender: models.SenderChangeResult = { id: 0 };
const emptyEmail: models.EmailSendResult = { messageId: '' };

abstract class BrevoQuery {
  protected abstract readonly contract: QueryDefinition;
  /** Bind the authenticated Brevo client. */
  constructor(protected readonly client: BrevoClient) {}
  /** Return the generated operation contract. */
  definition(): QueryDefinition { return this.contract; }
}

abstract class BrevoMutation {
  protected abstract readonly contract: MutationDefinition;
  /** Bind the authenticated Brevo client. */
  constructor(protected readonly client: BrevoClient) {}
  /** Return the generated operation contract. */
  definition(): MutationDefinition { return this.contract; }
  /** Return the stable Call ID for one logical mutation. */
  idempotencyKey(callID: string): string { return callID; }
}

/** Create a contact by email without updating an existing contact. */
export class CreateContactOperation extends BrevoMutation implements Mutation<models.CreateContactInput, models.ContactWriteResult> {
  protected readonly contract = definitions.CreateContactDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.CreateContactInput): Promise<MutationAttempt<models.ContactWriteResult>> {
    const attributes = input.attributes ?? {};
    if (!isPlainEmail(input.email) || !uppercaseAttributes(attributes)) return defect(call, emptyContactWrite);
    const document = { email: input.email, updateEnabled: false,
      ...(Object.keys(attributes).length ? { attributes } : {}) };
    return limitedCreate(this.client, call, this.contract, '/contacts', document, emptyContactWrite, 'created', response => ({
      id: positiveID(createdObject(response).id), email: input.email, created: true,
    }));
  }
}

/** List one page of contact IDs and emails. */
export class ListContactsOperation extends BrevoQuery implements Query<models.ListContactsInput, models.ContactsList> {
  protected readonly contract = definitions.ListContactsDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.ListContactsInput): Promise<QueryAttempt<models.ContactsList>> {
    let path: string | undefined;
    try {
      const limit = integer(input.limit), offset = integer(input.offset);
      if (typeof limit === 'number' && limit >= 0 && limit <= 1000 && signedBigInt(offset) >= 0n)
        path = '/contacts?' + new URLSearchParams({ limit: String(limit || 50), offset: String(signedBigInt(offset)) });
    } catch { return read(this.client, call, undefined, { contacts: [], count: 0 }, contactList); }
    return read(this.client, call, path, { contacts: [], count: 0 }, contactList);
  }
}

/** Set absolute attributes on a contact identified by email. */
export class UpdateContactOperation extends BrevoMutation implements Mutation<models.UpdateContactInput, models.ContactChangeResult> {
  protected readonly contract = definitions.UpdateContactDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.UpdateContactInput): Promise<MutationAttempt<models.ContactChangeResult>> {
    const empty = { email: '' };
    if (!isPlainEmail(input.email) || !input.attributes || !Object.keys(input.attributes).length ||
        !uppercaseAttributes(input.attributes)) return defect(call, empty);
    return noContent(this.client, call, 'PUT', '/contacts/' + escapeContactEmailPath(input.email),
      { attributes: input.attributes }, { email: input.email }, empty, 'updated');
  }
}

/** Delete a contact identified by email. */
export class DeleteContactOperation extends BrevoMutation implements Mutation<models.DeleteContactInput, models.ContactChangeResult> {
  protected readonly contract = definitions.DeleteContactDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.DeleteContactInput): Promise<MutationAttempt<models.ContactChangeResult>> {
    const empty = { email: '' };
    if (!isPlainEmail(input.email)) return defect(call, empty);
    return noContent(this.client, call, 'DELETE', '/contacts/' + escapeContactEmailPath(input.email),
      undefined, { email: input.email }, empty, 'deleted');
  }
}

/** List contact attribute names, categories, and types. */
export class ListAttributesOperation extends BrevoQuery implements Query<models.ListAttributesInput, models.AttributesList> {
  protected readonly contract = definitions.ListAttributesDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.ListAttributesInput): Promise<QueryAttempt<models.AttributesList>>;
  invoke(call: Call): Promise<QueryAttempt<models.AttributesList>> {
    return read(this.client, call, '/contacts/attributes', { attributes: [] }, attributeList);
  }
}

/** Create a contact attribute with its type, options, or formula. */
export class CreateAttributeOperation extends BrevoMutation implements Mutation<models.CreateAttributeInput, models.AttributeChangeResult> {
  protected readonly contract = definitions.CreateAttributeDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.CreateAttributeInput): Promise<MutationAttempt<models.AttributeChangeResult>> {
    const options = input.options ?? [], enumeration = input.enumeration ?? [], value = input.value ?? '', type = input.type ?? '';
    if (!validAttributeName(input.name) || !validAttributeInput(input.category, options, enumeration, value, type))
      return defect(call, emptyAttribute);
    return limitedCreate(this.client, call, this.contract, `/contacts/attributes/${input.category}/${input.name}`,
      attributeDocument(options, enumeration, value, type), emptyAttribute, 'created', () => ({ category: input.category, name: input.name }));
  }
}

/** Replace a contact attribute's choices or formula. */
export class UpdateAttributeOperation extends BrevoMutation implements Mutation<models.UpdateAttributeInput, models.AttributeChangeResult> {
  protected readonly contract = definitions.UpdateAttributeDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.UpdateAttributeInput): Promise<MutationAttempt<models.AttributeChangeResult>> {
    const options = input.options ?? [], enumeration = input.enumeration ?? [], value = input.value ?? '';
    if (!validAttributeName(input.name) || !validAttributeInput(input.category, options, enumeration, value))
      return defect(call, emptyAttribute);
    return noContent(this.client, call, 'PUT', `/contacts/attributes/${input.category}/${input.name}`,
      attributeDocument(options, enumeration, value), { category: input.category, name: input.name }, emptyAttribute, 'updated');
  }
}

/** Delete a contact attribute by category and name. */
export class DeleteAttributeOperation extends BrevoMutation implements Mutation<models.DeleteAttributeInput, models.AttributeChangeResult> {
  protected readonly contract = definitions.DeleteAttributeDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.DeleteAttributeInput): Promise<MutationAttempt<models.AttributeChangeResult>> {
    if (!attributeCategories.includes(input.category) || !validAttributeName(input.name))
      return defect(call, emptyAttribute);
    return noContent(this.client, call, 'DELETE', `/contacts/attributes/${input.category}/${input.name}`,
      undefined, { category: input.category, name: input.name }, emptyAttribute, 'deleted');
  }
}

/** List email sender IDs, names, addresses, and active status. */
export class ListSendersOperation extends BrevoQuery implements Query<models.ListSendersInput, models.SendersList> {
  protected readonly contract = definitions.ListSendersDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.ListSendersInput): Promise<QueryAttempt<models.SendersList>>;
  invoke(call: Call): Promise<QueryAttempt<models.SendersList>> {
    return read(this.client, call, '/senders', { senders: [] }, senderList);
  }
}

/** Create an email sender. Brevo sends an address verification message. */
export class CreateSenderOperation extends BrevoMutation implements Mutation<models.CreateSenderInput, models.SenderChangeResult> {
  protected readonly contract = definitions.CreateSenderDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.CreateSenderInput): Promise<MutationAttempt<models.SenderChangeResult>> {
    if (!isPlainEmail(input.email) || !input.name.trim()) return defect(call, emptySender);
    return limitedCreate(this.client, call, this.contract, '/senders', { email: input.email, name: input.name },
      emptySender, 'created', response => ({ id: positiveID(createdObject(response).id) }));
  }
}

/** Set an existing sender's display name. */
export class UpdateSenderOperation extends BrevoMutation implements Mutation<models.UpdateSenderInput, models.SenderChangeResult> {
  protected readonly contract = definitions.UpdateSenderDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.UpdateSenderInput): Promise<MutationAttempt<models.SenderChangeResult>> {
    let id: models.SignedInteger;
    try { id = positiveID(input.id); }
    catch { return defect(call, emptySender); }
    if (!input.name.trim()) return defect(call, emptySender);
    return noContent(this.client, call, 'PUT', `/senders/${signedBigInt(id)}`, { name: input.name }, { id }, emptySender, 'updated');
  }
}

/** Delete an email sender by numeric ID. */
export class DeleteSenderOperation extends BrevoMutation implements Mutation<models.DeleteSenderInput, models.SenderChangeResult> {
  protected readonly contract = definitions.DeleteSenderDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.DeleteSenderInput): Promise<MutationAttempt<models.SenderChangeResult>> {
    let id: models.SignedInteger;
    try { id = positiveID(input.id); }
    catch { return defect(call, emptySender); }
    return noContent(this.client, call, 'DELETE', `/senders/${signedBigInt(id)}`, undefined, { id }, emptySender, 'deleted');
  }
}

/** Send one transactional email with inline text or HTML content. */
export class SendEmailOperation extends BrevoMutation implements Mutation<models.SendEmailInput, models.EmailSendResult> {
  protected readonly contract = definitions.SendEmailDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.SendEmailInput): Promise<MutationAttempt<models.EmailSendResult>> {
    if (!isPlainEmail(input.senderEmail) || !isPlainEmail(input.toEmail) || !input.senderName.trim() ||
        !input.subject.trim() || !(input.textContent || input.htmlContent)) return defect(call, emptyEmail);
    const document = { sender: { email: input.senderEmail, name: input.senderName }, to: [{ email: input.toEmail }],
      subject: input.subject, ...(input.textContent ? { textContent: input.textContent } : {}),
      ...(input.htmlContent ? { htmlContent: input.htmlContent } : {}) };
    return limitedCreate(this.client, call, this.contract, '/smtp/email', document, emptyEmail, 'sent', sentEmail);
  }
}

/** Send one transactional email from a configured Brevo template. */
export class SendTemplateEmailOperation extends BrevoMutation implements Mutation<models.SendTemplateEmailInput, models.EmailSendResult> {
  protected readonly contract = definitions.SendTemplateEmailDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.SendTemplateEmailInput): Promise<MutationAttempt<models.EmailSendResult>> {
    let templateId: models.SignedInteger;
    try { templateId = positiveID(input.templateId); }
    catch { return defect(call, emptyEmail); }
    const params = input.params ?? {};
    if (!isPlainEmail(input.toEmail) || Object.keys(params).some(name => !name.trim())) return defect(call, emptyEmail);
    const document = { templateId, to: [{ email: input.toEmail }], ...(Object.keys(params).length ? { params } : {}) };
    return limitedCreate(this.client, call, this.contract, '/smtp/email', document, emptyEmail, 'sent', sentEmail);
  }
}

function object(value: unknown): RecordValue {
  const nativeJSON = JSON as typeof JSON & { isRawJSON(value: unknown): boolean };
  if (typeof value !== 'object' || value === null || Array.isArray(value) || nativeJSON.isRawJSON(value))
    throw new TypeError('Brevo did not return an object');
  return value as RecordValue;
}

function items(value: unknown, field: string): unknown[] {
  const list = object(value)[field];
  if (!Array.isArray(list)) throw new TypeError('Brevo did not return the expected list');
  return list as unknown[];
}

function text(value: unknown): string {
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError('Brevo returned invalid text');
  return value;
}

function requiredText(value: unknown): string {
  const result = text(value);
  if (!result) throw new TypeError('Brevo returned missing text');
  return result;
}

function integer(value: unknown): models.SignedInteger {
  return decodeSignedInteger(value ?? 0);
}

function signedBigInt(value: models.SignedInteger): bigint {
  return BigInt(typeof value === 'number' ? value : value.rawJSON);
}

function positiveID(value: unknown): models.SignedInteger {
  const result = integer(value);
  if (signedBigInt(result) <= 0n) throw new TypeError('Brevo did not return a positive ID');
  return result;
}

function contactList(value: unknown): models.ContactsList {
  const count = integer(object(value).count);
  if (signedBigInt(count) < 0n) throw new TypeError('Brevo returned an invalid count');
  const contacts = items(value, 'contacts').map(item => {
    const record = object(item), email = text(record.email), id = positiveID(record.id);
    if (email && !isPlainEmail(email)) throw new TypeError('Brevo returned an invalid contact email');
    return email ? { id, email } : { id };
  });
  return { contacts, count };
}

function attributeList(value: unknown): models.AttributesList {
  return { attributes: items(value, 'attributes').map(item => {
    const record = object(item);
    return { name: requiredText(record.name), category: requiredText(record.category), type: requiredText(record.type) };
  }) };
}

function senderList(value: unknown): models.SendersList {
  return { senders: items(value, 'senders').map(item => {
    const record = object(item), email = text(record.email);
    if (!isPlainEmail(email) || (record.active != null && typeof record.active !== 'boolean'))
      throw new TypeError('Brevo returned invalid sender data');
    return { id: positiveID(record.id), name: requiredText(record.name), email, active: record.active === true };
  }) };
}

function createdObject(response: BrevoResponse): RecordValue {
  if (response.bodyError) throw new TypeError('Brevo response body could not be read');
  return object(parseJSONNumberTokens(Buffer.from(response.body).toString('utf8')));
}

function sentEmail(response: BrevoResponse): models.EmailSendResult {
  return { messageId: requiredText(createdObject(response).messageId) };
}

function uppercaseAttributes(attributes: Record<string, string>): boolean {
  return Object.keys(attributes).every(name => name && name.toUpperCase() === name);
}

function validAttributeName(name: string): boolean {
  return /^[A-Z0-9_]{1,100}(?![\s\S])/.test(name);
}

function nonblankOption(value: string): boolean {
  return Boolean(value.trim()) && new TextEncoder().encode(value).length <= 200;
}

function validAttributeInput(category: string, options: readonly string[],
  enumeration: readonly models.AttributeEnumerationValue[], value: string, type?: string): boolean {
  if (category === 'normal') {
    if (enumeration.length || value || !options.every(nonblankOption)) return false;
    return type === undefined ? options.length > 0 : Boolean(type) && Boolean(options.length) === (type === 'multiple-choice');
  }
  if (category === 'category')
    return (type === undefined || type === 'category') && !options.length && !value &&
      enumeration.length > 0 && enumeration.every(item => nonblankOption(item.label));
  if (category === 'calculated' || category === 'global')
    return !type && Boolean(value.trim()) && !options.length && !enumeration.length;
  return category === 'transactional' && Boolean(type) && !value && !options.length && !enumeration.length;
}

function attributeDocument(options: readonly string[], enumeration: readonly models.AttributeEnumerationValue[],
  value: string, type = ''): RecordValue {
  return { ...(options.length ? { multiCategoryOptions: options } : {}),
    ...(enumeration.length ? { enumeration } : {}), ...(value ? { value } : {}), ...(type ? { type } : {}) };
}

/** Encode JSON with the same HTML and line separator escaping as Brevo's Go client. */
export function encodeBrevoPayload(value: RecordValue): Uint8Array {
  const text = JSON.stringify(value).replace(/[<>&\u2028\u2029]/gu,
    character => '\\u' + character.charCodeAt(0).toString(16).padStart(4, '0'));
  return Buffer.from(text);
}

/** Check for a structured provider refusal without evidence of a successful write. */
export function isDefiniteBrevoRefusal(response: BrevoResponse): boolean {
  if (response.bodyError || ![400, 401, 403, 404, 411, 413, 414, 415, 422].includes(response.status)) return false;
  const absent = (value: unknown) => value == null || (typeof value === 'object' && Object.keys(value).length === 0);
  try {
    const body = object(JSON.parse(Buffer.from(response.body).toString('utf8')) as unknown);
    return body.success !== true && ['data', 'result', 'results'].every(field => absent(body[field])) &&
      ['code', 'message', 'error', 'errors'].some(field => body[field] !== '' && !absent(body[field]));
  } catch { return false; }
}

function mutationBranch<T>(call: Call, branch: string, output: T, kind: Failure['kind'], message: string): MutationAttempt<T> {
  return newMutationBranch(branch, output, {}, brevoFailure(call.operation.operationId, kind, message));
}

function defect<T>(call: Call, output: T): MutationAttempt<T> {
  return mutationBranch(call, 'defect', output, 'VALIDATION', 'Brevo input is invalid or too large');
}

function retryKind(status: number): Failure['kind'] {
  return status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY';
}

async function read<T>(client: BrevoClient, call: Call, path: string | undefined, empty: T,
  parse: (value: unknown) => T): Promise<QueryAttempt<T>> {
  const operation = call.operation.operationId;
  const terminal = (branch: string, kind: Failure['kind'], message: string) =>
    newQueryBranch(branch, empty, {}, brevoFailure(operation, kind, message));
  if (path === undefined) return terminal('defect', 'VALIDATION', 'Brevo input is invalid');
  const request = await client.prepare(call, operation, 'GET', path);
  if ('failure' in request) return newQueryBranch('defect', empty, {}, request.failure);
  let result: BrevoResponse;
  try { result = await client.sendPrepared(request); }
  catch { return newQueryRetry(brevoFailure(operation, 'TRANSPORT', 'Brevo response is unavailable'), 0); }
  if (isRetryableStatus(result.status))
    return newQueryRetry(brevoFailure(operation, retryKind(result.status), 'Brevo asked to retry the read'), client.retryAfter(result));
  if (result.status !== 200) return terminal('providerRejected', rejectionFailureKind(result.status), 'Brevo rejected the read');
  if (result.bodyError === 'tooLarge') return terminal('invalidResponse', 'RESPONSE_TOO_LARGE', 'Brevo response exceeded the limit');
  if (result.bodyError) return newQueryRetry(brevoFailure(operation, 'TRANSPORT', 'Brevo response was interrupted'), 0);
  try { return newQueryBranch('listed', parse(parseJSONNumberTokens(Buffer.from(result.body).toString('utf8')))); }
  catch { return terminal('invalidResponse', 'PROTOCOL', 'Brevo returned invalid JSON'); }
}

async function noContent<T>(client: BrevoClient, call: Call, method: string, path: string, document: RecordValue | undefined,
  resultValue: T, empty: T, branch: string): Promise<MutationAttempt<T>> {
  const operation = call.operation.operationId;
  const retry = (kind: Failure['kind'], message: string, delay = 0) =>
    newMutationRetry<T>(brevoFailure(operation, kind, message), delay);
  const payload = document === undefined ? undefined : encodeBrevoPayload(document);
  if (payload && payload.byteLength > (1 << 20)) return defect(call, empty);
  const request = await client.prepare(call, operation, method, path, payload);
  const repeated = call.context.attempt > 1;
  if ('failure' in request) {
    if (repeated) return retry('TRANSPORT', 'An earlier Brevo write remains unconfirmed');
    return newMutationBranch('defect', empty, {}, request.failure);
  }
  let result: BrevoResponse;
  try { result = await client.sendPrepared(request); }
  catch { return retry('TRANSPORT', 'Brevo response is unavailable'); }
  if (isRetryableStatus(result.status)) return retry(retryKind(result.status), 'Brevo asked to retry the write', client.retryAfter(result));
  if (result.status === 204) {
    if (result.bodyError || result.body.byteLength) return retry('PROTOCOL', 'Brevo acknowledgment is invalid');
    return newMutationBranch(branch, resultValue);
  }
  if (repeated || !isDefiniteBrevoRefusal(result)) return retry('TRANSPORT', 'Brevo write outcome is unknown');
  if (result.status === 404) return mutationBranch(call, 'notFound', empty, 'NOT_FOUND', 'Brevo did not find the resource');
  return mutationBranch(call, 'providerRejected', empty, rejectionFailureKind(result.status), 'Brevo rejected the write');
}

async function limitedCreate<T>(client: BrevoClient, call: Call, definition: MutationDefinition, path: string,
  document: RecordValue, empty: T, branch: string, parse: (response: BrevoResponse) => T): Promise<MutationAttempt<T>> {
  const operation = call.operation.operationId;
  const payload = encodeBrevoPayload(document);
  if (payload.byteLength > (1 << 20)) return defect(call, empty);
  const retry = (kind: Failure['kind'], delay = 0) =>
    newMutationRetry<T>(brevoFailure(operation, kind, 'Brevo write may be retried'), delay);
  const uncertain = (kind: Failure['kind']) =>
    newMutationUncertain(empty, brevoFailure(operation, kind, 'Brevo write could not be confirmed'));
  const maxSends = call.maxSendsOverride ?? definitionMaxSends(definition);
  let fence: ReturnType<typeof newFence>;
  try { fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs!, { maxSends }); }
  catch { return mutationBranch(call, 'defect', empty, 'LOCAL_DEFECT', 'Brevo dispatch fence is invalid'); }
  const decision = await fence.decide();
  if (decision.kind === 'failClosed') return retry('TRANSPORT');
  if (decision.kind === 'readBackRequired') return uncertain('TRANSPORT');
  const request = await client.prepare(call, operation, 'POST', path, payload);
  if ('failure' in request) return newMutationBranch('defect', empty, {}, request.failure);
  const priorSends = decision.priorSendUpperBound ?? 0;
  const atCap = priorSends + 1 >= maxSends;
  let result: BrevoResponse;
  try { result = await fence.dispatch(signal => client.sendPrepared(request, signal)); }
  catch (error) {
    if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError)
      return retry('AVAILABILITY');
    return atCap ? uncertain('TRANSPORT') : retry('TRANSPORT');
  }
  if (result.status === 429 || result.status === 503) {
    try { await fence.recordCanResend(); }
    catch { return retry('AVAILABILITY'); }
    return retry('RATE_LIMIT', client.retryAfter(result));
  }
  if (isRetryableStatus(result.status)) return atCap ? uncertain('TRANSPORT') : retry('TRANSPORT');
  if (result.status !== 201) {
    if (priorSends || !isDefiniteBrevoRefusal(result)) return retry('TRANSPORT');
    try { await fence.recordCanResend(); }
    catch { return retry('TRANSPORT'); }
    return mutationBranch(call, 'providerRejected', empty, rejectionFailureKind(result.status), 'Brevo rejected the write');
  }
  try { return newMutationBranch(branch, parse(result)); }
  catch { return atCap ? uncertain('PROTOCOL') : retry('PROTOCOL'); }
}
