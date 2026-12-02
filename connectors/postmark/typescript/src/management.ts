// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence } from '@superdurable/connectors-sdk/singledispatch';
import emailAddresses from 'email-addresses';
import { postmarkHeader, type PostmarkClient, type PostmarkResponse } from './client.js';
import { goPathEscape } from './operations.js';
import * as definitions from './generated/definitions.js';
import { decodeSignedInteger, parseJSONNumberTokens } from './generated/models.js';
import type * as models from './generated/models.js';

type RecordValue = Record<string, unknown>;
type HTTPResult = Exclude<PostmarkResponse, { kind: 'transport' } | { kind: 'credentials' }>;
type Write = { method: string; path: string; branch: string; body?: RecordValue | Uint8Array };
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const inboundStatuses = ['', 'blocked', 'processed', 'queued', 'failed', 'scheduled'];
const emptyTemplate: models.Template = { TemplateId: 0, Name: '', Alias: '', Active: false };
const emptyBounce: models.Bounce = { ID: 0, Type: '', Email: '', Inactive: false, CanActivate: false };
const emptyEmail: models.SentEmail = { MessageID: '', To: '' };
const emptyInbound: models.InboundMessage = { MessageID: '', From: '', To: '', Subject: '', Status: '' };
const emptySuppression: models.SuppressionAction = { EmailAddress: '', Status: '' };
const emptyInboundAction: models.InboundMessageAction = { messageId: '', accepted: false };

abstract class PostmarkQuery {
  protected abstract readonly contract: QueryDefinition;
  /** Bind the authenticated Postmark client. */
  constructor(protected readonly client: PostmarkClient) {}
  /** Return the generated operation contract. */
  definition(): QueryDefinition { return this.contract; }
}

abstract class PostmarkMutation {
  protected abstract readonly contract: MutationDefinition;
  /** Bind the authenticated Postmark client. */
  constructor(protected readonly client: PostmarkClient) {}
  /** Return the generated operation contract. */
  definition(): MutationDefinition { return this.contract; }
  /** Return the stable Call ID for the logical write. */
  idempotencyKey(callID: string): string { return callID; }
}

/** Send one transactional email with a durable dispatch fence and call-specific read-back marker. */
export class SendEmailOperation extends PostmarkMutation implements Mutation<models.SendEmailInput, models.SentEmail> {
  protected readonly contract = definitions.SendEmailDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.SendEmailInput): Promise<MutationAttempt<models.SentEmail>> {
    if (!validEmail(input.from) || !validEmail(input.to) || !input.subject.trim() || !input.textBody.trim())
      return mutationBranch(call, 'defect', emptyEmail, 'VALIDATION');
    const marker = call.idempotencyKey ?? '';
    const body = { From: input.from, To: input.to, Subject: input.subject, TextBody: input.textBody, Metadata: { dex_call_id: marker } };
    return limitedWrite(this.client, call, this.contract, { method: 'POST', path: '/email', branch: 'sent', body },
      emptyEmail, () => findSentEmail(this.client, call, marker, input.to, input.subject), sentEmail);
  }
}

/** ListTemplates through the Postmark server-token Templates API. */
export class ListTemplatesOperation extends PostmarkQuery implements Query<models.ListTemplatesInput, models.TemplatePage> {
  protected readonly contract = definitions.ListTemplatesDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.ListTemplatesInput): Promise<QueryAttempt<models.TemplatePage>> {
    return query(this.client, call, pagePath('/templates', input.count, input.offset, false),
      { TotalCount: 0, Templates: [] }, 'listed', body => {
        const doc = document(body);
        return { TotalCount: integer(field(doc, 'TotalCount')), Templates: items(doc, 'Templates').map(value => template(value)) };
      });
  }
}

/** GetTemplate through the Postmark server-token Templates API. */
export class GetTemplateOperation extends PostmarkQuery implements Query<models.GetTemplateInput, models.Template> {
  protected readonly contract = definitions.GetTemplateDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.GetTemplateInput): Promise<QueryAttempt<models.Template>> {
    const path = input.templateIdOrAlias.trim() ? '/templates/' + goPathEscape(input.templateIdOrAlias) : undefined;
    return query(this.client, call, path, emptyTemplate, 'found', body => template(document(body), true));
  }
}

/** CreateTemplate through the Postmark server-token Templates API. */
export class CreateTemplateOperation extends PostmarkMutation implements Mutation<models.CreateTemplateInput, models.Template> {
  protected readonly contract = definitions.CreateTemplateDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.CreateTemplateInput): Promise<MutationAttempt<models.Template>> {
    const alias = 'dex-' + (call.idempotencyKey ?? '');
    const value = templateDocument(input, alias);
    if (!value) return mutationBranch(call, 'defect', emptyTemplate, 'VALIDATION');
    return limitedWrite(this.client, call, this.contract,
      { method: 'POST', path: '/templates', branch: 'created', body: value }, emptyTemplate,
      () => findCreatedTemplate(this.client, call, alias, input), record => {
        const result = template(record, true);
        if (result.Alias !== alias) throw new TypeError('Postmark template alias did not match');
        return [result, String(signed(result.TemplateId))];
      });
  }
}

/** UpdateTemplate through the Postmark server-token Templates API. */
export class UpdateTemplateOperation extends PostmarkMutation implements Mutation<models.UpdateTemplateInput, models.Template> {
  protected readonly contract = definitions.UpdateTemplateDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.UpdateTemplateInput): Promise<MutationAttempt<models.Template>> {
    const alias = input.alias ?? '';
    const value = templateDocument(input, alias);
    if (!value || !input.templateIdOrAlias.trim() || (alias && !/^[A-Za-z][A-Za-z0-9._-]*(?![\s\S])/.test(alias)))
      return mutationBranch(call, 'defect', emptyTemplate, 'VALIDATION');
    return safeWrite(this.client, call, { method: 'PUT', path: '/templates/' + goPathEscape(input.templateIdOrAlias),
      branch: 'updated', body: value }, emptyTemplate, record => template(record, true));
  }
}

/** DeleteTemplate through the Postmark server-token Templates API. */
export class DeleteTemplateOperation extends PostmarkMutation implements Mutation<models.DeleteTemplateInput, models.DeletedTemplate> {
  protected readonly contract = definitions.DeleteTemplateDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.DeleteTemplateInput): Promise<MutationAttempt<models.DeletedTemplate>> {
    if (!input.templateIdOrAlias.trim()) return mutationBranch(call, 'defect', { deleted: false }, 'VALIDATION');
    return deleteTemplate(this.client, call, input.templateIdOrAlias);
  }
}

/** ListBounces through the Postmark server-token Bounce API. */
export class ListBouncesOperation extends PostmarkQuery implements Query<models.ListBouncesInput, models.BouncePage> {
  protected readonly contract = definitions.ListBouncesDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.ListBouncesInput): Promise<QueryAttempt<models.BouncePage>> {
    return query(this.client, call, pagePath('/bounces', input.count, input.offset, true),
      { TotalCount: 0, Bounces: [] }, 'listed', body => {
        const doc = document(body);
        return { TotalCount: integer(field(doc, 'TotalCount')), Bounces: items(doc, 'Bounces').map(value => bounce(value)) };
      });
  }
}

/** GetBounce through the Postmark server-token Bounce API. */
export class GetBounceOperation extends PostmarkQuery implements Query<models.GetBounceInput, models.Bounce> {
  protected readonly contract = definitions.GetBounceDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.GetBounceInput): Promise<QueryAttempt<models.Bounce>> {
    const id = positiveID(input.bounceId);
    return query(this.client, call, id === undefined ? undefined : `/bounces/${id}`, emptyBounce, 'found', body => bounce(document(body), true));
  }
}

/** ActivateBounce through the Postmark server-token Bounce API. */
export class ActivateBounceOperation extends PostmarkMutation implements Mutation<models.ActivateBounceInput, models.Bounce> {
  protected readonly contract = definitions.ActivateBounceDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.ActivateBounceInput): Promise<MutationAttempt<models.Bounce>> {
    const id = positiveID(input.bounceId);
    if (id === undefined) return mutationBranch(call, 'defect', emptyBounce, 'VALIDATION');
    return safeWrite(this.client, call, { method: 'PUT', path: `/bounces/${id}/activate`, branch: 'activated', body: new Uint8Array() },
      emptyBounce, record => bounce(field(record, 'Bounce'), true));
  }
}

/** ListSuppressions through the Postmark server-token Suppressions API. */
export class ListSuppressionsOperation extends PostmarkQuery implements Query<models.ListSuppressionsInput, models.SuppressionPage> {
  protected readonly contract = definitions.ListSuppressionsDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.ListSuppressionsInput): Promise<QueryAttempt<models.SuppressionPage>> {
    let path: string | undefined;
    if (validStream(input.streamId) && (!input.emailAddress || validEmail(input.emailAddress))) {
      path = `/message-streams/${goPathEscape(input.streamId)}/suppressions/dump`;
      if (input.emailAddress) path += '?' + new URLSearchParams({ EmailAddress: input.emailAddress });
    }
    return query(this.client, call, path, { Suppressions: [] }, 'listed', body => ({
      Suppressions: items(document(body), 'Suppressions').map(suppression),
    }));
  }
}

/** CreateSuppression through the Postmark server-token Suppressions API. */
export class CreateSuppressionOperation extends PostmarkMutation implements Mutation<models.CreateSuppressionInput, models.SuppressionAction> {
  protected readonly contract = definitions.CreateSuppressionDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.CreateSuppressionInput): Promise<MutationAttempt<models.SuppressionAction>> {
    return changeSuppression(this.client, call, input.streamId, input.emailAddress, false);
  }
}

/** DeleteSuppression through the Postmark server-token Suppressions API. */
export class DeleteSuppressionOperation extends PostmarkMutation implements Mutation<models.DeleteSuppressionInput, models.SuppressionAction> {
  protected readonly contract = definitions.DeleteSuppressionDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.DeleteSuppressionInput): Promise<MutationAttempt<models.SuppressionAction>> {
    return changeSuppression(this.client, call, input.streamId, input.emailAddress, true);
  }
}

/** Send one transactional email using a Postmark template alias and model. */
export class SendEmailWithTemplateOperation extends PostmarkMutation implements Mutation<models.SendEmailWithTemplateInput, models.SentEmail> {
  protected readonly contract = definitions.SendEmailWithTemplateDefinition;
  /** Run the operation through the authenticated client. */
  async invoke(call: Call, input: models.SendEmailWithTemplateInput): Promise<MutationAttempt<models.SentEmail>> {
    if (!validEmail(input.from) || !validEmail(input.to) || !input.templateAlias.trim() ||
        !input.templateModel || !Object.keys(input.templateModel).length) return mutationBranch(call, 'defect', emptyEmail, 'VALIDATION');
    const marker = call.idempotencyKey ?? '';
    const body = { From: input.from, To: input.to, TemplateAlias: input.templateAlias,
      TemplateModel: input.templateModel, Metadata: { dex_call_id: marker } };
    return limitedWrite(this.client, call, this.contract, { method: 'POST', path: '/email/withTemplate', branch: 'sent', body },
      emptyEmail, () => findSentEmail(this.client, call, marker, input.to), sentEmail);
  }
}

/** ListInboundMessages through the Postmark server-token Messages API. */
export class ListInboundMessagesOperation extends PostmarkQuery implements Query<models.ListInboundMessagesInput, models.InboundMessagePage> {
  protected readonly contract = definitions.ListInboundMessagesDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.ListInboundMessagesInput): Promise<QueryAttempt<models.InboundMessagePage>> {
    const status = input.status ?? '';
    const path = inboundStatuses.includes(status) ? pagePath('/messages/inbound', input.count, input.offset, true, status) : undefined;
    return query(this.client, call, path, { TotalCount: 0, InboundMessages: [] }, 'listed', body => {
      const doc = document(body);
      return { TotalCount: integer(field(doc, 'TotalCount')), InboundMessages: items(doc, 'InboundMessages').map(value => inbound(value)) };
    });
  }
}

/** GetInboundMessageDetails through the Postmark server-token Messages API. */
export class GetInboundMessageDetailsOperation extends PostmarkQuery implements Query<models.GetInboundMessageDetailsInput, models.InboundMessage> {
  protected readonly contract = definitions.GetInboundMessageDetailsDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.GetInboundMessageDetailsInput): Promise<QueryAttempt<models.InboundMessage>> {
    const path = input.messageId.trim() ? `/messages/inbound/${goPathEscape(input.messageId)}/details` : undefined;
    return query(this.client, call, path, emptyInbound, 'found', body => inbound(document(body), true), 'notFound');
  }
}

/** BypassInboundMessage through the Postmark server-token Messages API. */
export class BypassInboundMessageOperation extends PostmarkMutation implements Mutation<models.InboundMessageActionInput, models.InboundMessageAction> {
  protected readonly contract = definitions.BypassInboundMessageDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.InboundMessageActionInput): Promise<MutationAttempt<models.InboundMessageAction>> {
    return changeInbound(this.client, call, this.contract, input.messageId, 'bypass', 'Blocked', 'bypassed');
  }
}

/** RetryInboundMessage through the Postmark server-token Messages API. */
export class RetryInboundMessageOperation extends PostmarkMutation implements Mutation<models.InboundMessageActionInput, models.InboundMessageAction> {
  protected readonly contract = definitions.RetryInboundMessageDefinition;
  /** Run the operation through the authenticated client. */
  invoke(call: Call, input: models.InboundMessageActionInput): Promise<MutationAttempt<models.InboundMessageAction>> {
    return changeInbound(this.client, call, this.contract, input.messageId, 'retry', 'Failed', 'retried');
  }
}

function field(record: RecordValue, name: string): unknown {
  if (Object.hasOwn(record, name)) return record[name];
  const match = Object.keys(record).find(key => key.toLowerCase() === name.toLowerCase());
  return match === undefined ? undefined : record[match];
}

function object(value: unknown): RecordValue {
  if (value == null) return {};
  const nativeJSON = JSON as typeof JSON & { isRawJSON(value: unknown): boolean };
  if (typeof value !== 'object' || Array.isArray(value) || nativeJSON.isRawJSON(value))
    throw new TypeError('Postmark returned an invalid object');
  return value as RecordValue;
}

function document(body: Uint8Array): RecordValue {
  return object(parseJSONNumberTokens(Buffer.from(body).toString('utf8')));
}

function text(record: RecordValue, name: string): string {
  const value = field(record, name);
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError('Postmark returned an invalid string');
  return value;
}

function integer(value: unknown): models.SignedInteger {
  return decodeSignedInteger(value ?? 0);
}

function signed(value: models.SignedInteger): bigint {
  return BigInt(typeof value === 'number' ? value : value.rawJSON);
}

function boolean(value: unknown): boolean {
  if (value == null) return false;
  if (typeof value !== 'boolean') throw new TypeError('Postmark returned an invalid boolean');
  return value;
}

function items(record: RecordValue, name: string): unknown[] {
  const values = field(record, name);
  if (!Array.isArray(values)) throw new TypeError('Postmark list is missing');
  return values as unknown[];
}

function template(value: unknown, requireID = false): models.Template {
  const record = object(value), id = integer(field(record, 'TemplateId'));
  if (requireID && signed(id) <= 0n) throw new TypeError('Postmark template ID is missing');
  const Subject = text(record, 'Subject'), TextBody = text(record, 'TextBody'), HtmlBody = text(record, 'HtmlBody');
  return { TemplateId: id, Name: text(record, 'Name'), Alias: text(record, 'Alias'), Active: boolean(field(record, 'Active')),
    ...(Subject ? { Subject } : {}), ...(TextBody ? { TextBody } : {}), ...(HtmlBody ? { HtmlBody } : {}) };
}

function bounce(value: unknown, requireID = false): models.Bounce {
  const record = object(value), id = integer(field(record, 'ID'));
  if (requireID && signed(id) <= 0n) throw new TypeError('Postmark bounce ID is missing');
  const MessageID = text(record, 'MessageID');
  return { ID: id, Type: text(record, 'Type'), Email: text(record, 'Email'), Inactive: boolean(field(record, 'Inactive')),
    CanActivate: boolean(field(record, 'CanActivate')), ...(MessageID ? { MessageID } : {}) };
}

function inbound(value: unknown, requireID = false): models.InboundMessage {
  const record = object(value), MessageID = text(record, 'MessageID');
  if (requireID && !MessageID) throw new TypeError('Postmark inbound message ID is missing');
  const BlockedReason = text(record, 'BlockedReason');
  return { MessageID, From: text(record, 'From'), To: text(record, 'To'), Subject: text(record, 'Subject'),
    Status: text(record, 'Status'), ...(BlockedReason ? { BlockedReason } : {}) };
}

function suppression(value: unknown): models.Suppression {
  const record = object(value), CreatedAt = text(record, 'CreatedAt');
  return { EmailAddress: text(record, 'EmailAddress'), SuppressionReason: text(record, 'SuppressionReason'),
    Origin: text(record, 'Origin'), ...(CreatedAt ? { CreatedAt } : {}) };
}

function sentEmail(record: RecordValue): [models.SentEmail, string] {
  const MessageID = text(record, 'MessageID');
  if (!MessageID) throw new TypeError('Postmark sent message ID is missing');
  return [{ MessageID, To: text(record, 'To') }, MessageID];
}

function pagePath(path: string, countInput: unknown, offsetInput: unknown, bounded: boolean, status = ''): string | undefined {
  try {
    const rawCount = signed(integer(countInput));
    const count = rawCount === 0n ? 50n : rawCount;
    const offset = signed(integer(offsetInput));
    if (count < 1n || count > 500n || offset < 0n || (bounded && count + offset > 10_000n)) return undefined;
    return path + '?' + new URLSearchParams({ count: String(count), offset: String(offset), ...(status ? { status } : {}) });
  } catch { return undefined; }
}

function positiveID(value: unknown): bigint | undefined {
  try {
    const id = signed(integer(value));
    return id > 0n ? id : undefined;
  } catch { return undefined; }
}

function validEmail(value: string): boolean {
  const parsed = emailAddresses.parseOneAddress({ input: value, rfc6532: true });
  return parsed?.type === 'mailbox' && parsed.address === value;
}

function validStream(value: string): boolean {
  return Boolean(value) && value.trim() === value && !value.includes('/');
}

function templateDocument(input: models.CreateTemplateInput | models.UpdateTemplateInput, alias: string): RecordValue | undefined {
  const text = input.textBody ?? '', html = input.htmlBody ?? '';
  if (!input.name.trim() || !input.subject.trim() || !(text.trim() || html.trim())) return undefined;
  return { Name: input.name, Subject: input.subject, TextBody: text, HtmlBody: html, ...(alias ? { Alias: alias } : {}) };
}

function failure(call: Call, kind: Failure['kind'], message: string): Failure {
  return { kind, provider: 'postmark', operation: call.operation.operationId, message };
}

function mutationBranch<T>(call: Call, branch: string, empty: T, kind: Failure['kind']): MutationAttempt<T> {
  return newMutationBranch(branch, empty, {}, failure(call, kind, 'Postmark operation could not be completed'));
}

function retry<T>(call: Call, kind: Failure['kind'], delay = 0): MutationAttempt<T> {
  return newMutationRetry(failure(call, kind, 'Postmark operation may be retried'), delay);
}

function statusOf(result: HTTPResult): number {
  return result.kind === 'response' ? result.response.status : result.status;
}

function headersOf(result: HTTPResult) {
  return result.kind === 'response' ? result.response.headers : result.headers;
}

function decode(client: PostmarkClient, result: HTTPResult): RecordValue {
  if (result.kind !== 'response' || client.isBodyTooLarge(result.response.body))
    throw new TypeError('Postmark response body is unavailable');
  return document(result.response.body);
}

function definiteRefusal(client: PostmarkClient, result: HTTPResult): boolean {
  if (!refusalStatuses.has(statusOf(result))) return false;
  try {
    const record = decode(client, result);
    return signed(integer(field(record, 'ErrorCode'))) !== 0n && Boolean(text(record, 'Message').trim());
  } catch { return false; }
}

function missingTemplate(result: HTTPResult): boolean {
  const status = statusOf(result);
  return status === 404 || (status === 422 && postmarkHeader(headersOf(result), 'x-pm-apierrorcode') === '1101');
}

function encode(body: Write['body']): Uint8Array | undefined {
  if (body === undefined || body instanceof Uint8Array) return body;
  return Buffer.from(JSON.stringify(body));
}

async function query<T>(client: PostmarkClient, call: Call, path: string | undefined, empty: T,
  branch: string, parse: (body: Uint8Array) => T, notFound = ''): Promise<QueryAttempt<T>> {
  if (path === undefined) return newQueryBranch('defect', empty, {}, failure(call, 'VALIDATION', 'Postmark input is invalid'));
  return client.classify(call.operation.operationId, await client.request(call, path), empty, branch, notFound, parse);
}

async function safeWrite<T>(client: PostmarkClient, call: Call, write: Write, empty: T,
  parse: (record: RecordValue) => T, isSuppression = false): Promise<MutationAttempt<T>> {
  let payload: Uint8Array | undefined;
  try { payload = encode(write.body); }
  catch { return mutationBranch(call, 'defect', empty, 'LOCAL_DEFECT'); }
  const request = await client.prepare(call, write.method, write.path, payload);
  if (!request) return mutationBranch(call, 'defect', empty, 'AUTHENTICATION');
  const result = await client.sendPrepared(request);
  if (result.kind === 'transport' || result.kind === 'credentials') return retry(call, 'AVAILABILITY');
  const status = statusOf(result);
  if (status === 429) return retry(call, 'RATE_LIMIT', client.retryAfter(headersOf(result)));
  if (status === 408 || status >= 500) return retry(call, 'AVAILABILITY', isSuppression ? 0 : client.retryAfter(headersOf(result)));
  if (status === 409 && !isSuppression) {
    try {
      if (result.kind === 'response' && result.response.body.length <= 65_536 &&
          document(result.response.body).name === 'invalid_idempotent_request')
        return mutationBranch(call, 'providerRejected', empty, 'PROVIDER_REJECTION');
    } catch { return retry(call, 'AVAILABILITY'); }
    return retry(call, 'AVAILABILITY');
  }
  if (status !== 200 && (isSuppression || (status !== 201 && status !== 202))) {
    if (definiteRefusal(client, result)) return mutationBranch(call, 'providerRejected', empty, 'PROVIDER_REJECTION');
    return retry(call, 'TRANSPORT');
  }
  if (result.kind === 'interrupted') return retry(call, 'AVAILABILITY');
  if (result.kind === 'oversized' || (result.kind === 'response' && client.isBodyTooLarge(result.response.body)))
    return retry(call, 'RESPONSE_TOO_LARGE');
  try {
    const value = parse(decode(client, result));
    if (isSuppression && (value as models.SuppressionAction).Status === 'Failed')
      return mutationBranch(call, 'providerRejected', empty, 'PROVIDER_REJECTION');
    return newMutationBranch(write.branch, value);
  } catch { return retry(call, 'PROTOCOL'); }
}

async function deleteTemplate(client: PostmarkClient, call: Call, name: string): Promise<MutationAttempt<models.DeletedTemplate>> {
  const empty = { deleted: false };
  const request = await client.prepare(call, 'DELETE', '/templates/' + goPathEscape(name));
  if (!request) return mutationBranch(call, 'defect', empty, 'AUTHENTICATION');
  const result = await client.sendPrepared(request);
  if (result.kind === 'transport' || result.kind === 'credentials') return retry(call, 'AVAILABILITY');
  const status = statusOf(result);
  if (status === 429) return retry(call, 'RATE_LIMIT', client.retryAfter(headersOf(result)));
  if (status === 408 || status >= 500) return retry(call, 'AVAILABILITY');
  if (missingTemplate(result)) return newMutationBranch('deleted', { deleted: true });
  if (status !== 200) return mutationBranch(call, 'providerRejected', empty, 'PROVIDER_REJECTION');
  if (result.kind !== 'response' || client.isBodyTooLarge(result.response.body)) return retry(call, 'AVAILABILITY');
  try {
    if (signed(integer(field(document(result.response.body), 'ErrorCode'))) === 0n)
      return newMutationBranch('deleted', { deleted: true });
  } catch { return mutationBranch(call, 'defect', empty, 'PROTOCOL'); }
  return mutationBranch(call, 'defect', empty, 'PROTOCOL');
}

async function limitedWrite<T>(client: PostmarkClient, call: Call, definition: MutationDefinition, write: Write,
  empty: T, readBack: () => Promise<T | undefined>, parse: (record: RecordValue) => [T, string]): Promise<MutationAttempt<T>> {
  const uncertain = (kind: Failure['kind']) =>
    newMutationUncertain(empty, failure(call, kind, 'Postmark write could not be confirmed'));
  const maxSends = call.maxSendsOverride ?? definitionMaxSends(definition);
  let fence: ReturnType<typeof newFence>;
  try { fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs!, { maxSends }); }
  catch { return mutationBranch(call, 'defect', empty, 'LOCAL_DEFECT'); }
  const decision = await fence.decide();
  if (decision.kind === 'failClosed') return retry(call, 'AVAILABILITY');
  if (decision.kind !== 'sendAllowed') {
    try {
      const confirmed = await readBack();
      if (confirmed !== undefined) return newMutationBranch(write.branch, confirmed);
    } catch { return retry(call, 'AVAILABILITY'); }
    if (decision.kind === 'readBackRequired') return uncertain('TRANSPORT');
  }
  let payload: Uint8Array | undefined;
  try { payload = encode(write.body); }
  catch { return mutationBranch(call, 'defect', empty, 'LOCAL_DEFECT'); }
  const prepared = await client.prepare(call, write.method, write.path, payload);
  const priorSends = decision.priorSendUpperBound ?? 0;
  if (!prepared) return priorSends ? uncertain('AUTHENTICATION') : mutationBranch(call, 'defect', empty, 'AUTHENTICATION');
  let result: PostmarkResponse;
  try { result = await fence.dispatch(signal => client.sendPrepared(prepared, signal)); }
  catch (error) {
    if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError)
      return retry(call, 'AVAILABILITY');
    return retry(call, 'TRANSPORT');
  }
  if (result.kind === 'transport' || result.kind === 'credentials') return retry(call, 'TRANSPORT');
  const status = statusOf(result);
  try {
    if (status === 429 || status === 503) {
      await fence.recordCanResend();
      return retry(call, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', client.retryAfter(headersOf(result)));
    }
    if (status === 408 || status >= 500) return retry(call, 'AVAILABILITY');
    if (status !== 200) {
      if (!definiteRefusal(client, result)) return retry(call, 'TRANSPORT');
      await fence.recordCanResend();
      if (!priorSends) return mutationBranch(call, 'providerRejected', empty, 'PROVIDER_REJECTION');
      if (priorSends >= maxSends) return uncertain('PROVIDER_REJECTION');
      return retry(call, 'TRANSPORT');
    }
    if (result.kind !== 'response' || client.isBodyTooLarge(result.response.body)) return retry(call, 'TRANSPORT');
    let accepted: [T, string];
    try { accepted = parse(document(result.response.body)); }
    catch { return retry(call, 'PROTOCOL'); }
    await fence.recordProviderId(accepted[1]);
    return newMutationBranch(write.branch, accepted[0]);
  } catch { return retry(call, 'AVAILABILITY'); }
}

async function lookup(client: PostmarkClient, call: Call, path: string): Promise<HTTPResult> {
  const result = await client.request(call, path);
  if (result.kind === 'credentials' || result.kind === 'transport') throw new TypeError('Postmark lookup failed');
  return result;
}

async function findCreatedTemplate(client: PostmarkClient, call: Call, alias: string,
  input: models.CreateTemplateInput): Promise<models.Template | undefined> {
  const result = await lookup(client, call, '/templates/' + goPathEscape(alias));
  if (missingTemplate(result)) return undefined;
  if (statusOf(result) !== 200) throw new TypeError('Postmark template lookup failed');
  const value = template(decode(client, result), true);
  if (value.Alias !== alias || value.Name !== input.name || (value.Subject ?? '') !== input.subject ||
      (value.TextBody ?? '') !== (input.textBody ?? '') || (value.HtmlBody ?? '') !== (input.htmlBody ?? ''))
    throw new TypeError('Postmark template does not match the call');
  return value;
}

async function findSentEmail(client: PostmarkClient, call: Call, marker: string, recipient: string,
  subject?: string): Promise<models.SentEmail | undefined> {
  const query = new URLSearchParams({ count: '50', metadata_dex_call_id: marker, offset: '0' });
  const result = await lookup(client, call, '/messages/outbound?' + query);
  if (statusOf(result) !== 200) throw new TypeError('Postmark outbound lookup failed');
  const messages = items(decode(client, result), 'Messages').map(item => {
    const record = object(item);
    const recipients = field(record, 'To') == null ? [] : items(record, 'To').map(entry => text(object(entry), 'Email'));
    return { id: text(record, 'MessageID'), subject: text(record, 'Subject'), recipients };
  });
  const match = messages.find(message => message.id && (subject === undefined || message.subject === subject) && message.recipients.includes(recipient));
  return match ? { MessageID: match.id, To: recipient } : undefined;
}

async function confirmInboundAction(client: PostmarkClient, call: Call, path: string, messageId: string,
  previousStatus: string): Promise<models.InboundMessageAction | undefined> {
  const result = await lookup(client, call, path + '/details');
  if (statusOf(result) !== 200) throw new TypeError('Postmark inbound lookup failed');
  const message = inbound(decode(client, result), true);
  return message.MessageID === messageId && message.Status && message.Status.toLowerCase() !== previousStatus.toLowerCase()
    ? { messageId, accepted: true } : undefined;
}

async function changeInbound(client: PostmarkClient, call: Call, definition: MutationDefinition, messageId: string,
  action: string, previousStatus: string, branch: string): Promise<MutationAttempt<models.InboundMessageAction>> {
  if (!messageId.trim()) return mutationBranch(call, 'defect', emptyInboundAction, 'VALIDATION');
  const path = '/messages/inbound/' + goPathEscape(messageId);
  return limitedWrite(client, call, definition, { method: 'PUT', path: path + '/' + action, branch, body: new Uint8Array() },
    emptyInboundAction, () => confirmInboundAction(client, call, path, messageId, previousStatus), record => {
      if (signed(integer(field(record, 'ErrorCode'))) !== 0n || !text(record, 'Message'))
        throw new TypeError('Postmark did not confirm inbound action');
      return [{ messageId, accepted: true }, messageId];
    });
}

async function changeSuppression(client: PostmarkClient, call: Call, stream: string, email: string,
  isDelete: boolean): Promise<MutationAttempt<models.SuppressionAction>> {
  if (!validStream(stream) || !validEmail(email)) return mutationBranch(call, 'defect', emptySuppression, 'VALIDATION');
  const path = '/message-streams/' + goPathEscape(stream) + '/suppressions' + (isDelete ? '/delete' : '');
  const branch = isDelete ? 'deleted' : 'suppressed';
  return safeWrite(client, call, { method: 'POST', path, branch, body: { Suppressions: [{ EmailAddress: email }] } },
    emptySuppression, record => {
      const entries = items(record, 'Suppressions');
      if (entries.length !== 1) throw new TypeError('Postmark suppression response has an invalid item count');
      const entry = object(entries[0]);
      const EmailAddress = text(entry, 'EmailAddress'), Status = text(entry, 'Status');
      if (EmailAddress !== email || !['Failed', isDelete ? 'Deleted' : 'Suppressed'].includes(Status))
        throw new TypeError('Postmark suppression response does not match the input');
      return { EmailAddress, Status };
    }, true);
}
