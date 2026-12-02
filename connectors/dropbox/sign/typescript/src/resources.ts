// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { isIP } from 'node:net';
import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import {
  decodeSignatureRequest, emptyStatus, escapePathSegment, isObject, isValidSignatureRequestID,
  type DropboxSignClient, type Exchange,
} from './client.js';
import {
  ListSignatureRequestsDefinition,
  SendSignatureRequestDefinition,
  SendSignatureRequestWithTemplateDefinition,
  CancelIncompleteSignatureRequestDefinition,
  RemindSignatureRequestDefinition,
  UpdateSignerNameDefinition,
  ListTemplatesDefinition,
  GetTemplateDefinition,
  DeleteTemplateDefinition,
} from './generated/definitions.js';
import type {
  CancellationQueued,
  DeletedTemplate,
  GetSignatureRequestInput,
  ListSignatureRequestsInput,
  ListTemplatesInput,
  RemindSignatureRequestInput,
  SendSignatureRequestInput,
  SendSignatureRequestWithTemplateInput,
  SignatureRequestPage,
  SignatureRequestSigner,
  SignatureRequestStatus,
  TemplateIdentityInput,
  TemplateMetadata,
  TemplatesPage,
  UpdateSignerNameInput,
  UpdatedSignerName,
} from './generated/models.js';


/** List one page of Dropbox Sign signature requests. */
export class ListSignatureRequestsOperation implements Query<ListSignatureRequestsInput, SignatureRequestPage> {
  /** Bind the authenticated client. */
  constructor(private readonly client: DropboxSignClient) {}

  /** Return the generated operation contract. */
  definition(): QueryDefinition { return ListSignatureRequestsDefinition; }
  /** List one page of Dropbox Sign signature requests. */
  invoke(call: Call, input: ListSignatureRequestsInput): Promise<QueryAttempt<SignatureRequestPage>> {
    return listSignatureRequests(this.client, call, input);
  }
}

/** Send public documents to the selected signers. */
export class SendSignatureRequestOperation implements Mutation<SendSignatureRequestInput, SignatureRequestStatus> {
  /** Bind the authenticated client. */
  constructor(private readonly client: DropboxSignClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return SendSignatureRequestDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Send public documents to the selected signers. */
  invoke(call: Call, input: SendSignatureRequestInput): Promise<MutationAttempt<SignatureRequestStatus>> {
    return sendSignatureRequest(this.client, call, input);
  }
}

/** Send a Dropbox Sign request using templates. */
export class SendSignatureRequestWithTemplateOperation implements Mutation<SendSignatureRequestWithTemplateInput, SignatureRequestStatus> {
  /** Bind the authenticated client. */
  constructor(private readonly client: DropboxSignClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return SendSignatureRequestWithTemplateDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Send a Dropbox Sign request using templates. */
  invoke(call: Call, input: SendSignatureRequestWithTemplateInput): Promise<MutationAttempt<SignatureRequestStatus>> {
    return sendSignatureRequestWithTemplate(this.client, call, input);
  }
}

/** Queue cancellation of an incomplete signature request. */
export class CancelIncompleteSignatureRequestOperation implements Mutation<GetSignatureRequestInput, CancellationQueued> {
  /** Bind the authenticated client. */
  constructor(private readonly client: DropboxSignClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return CancelIncompleteSignatureRequestDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Queue cancellation of an incomplete signature request. */
  invoke(call: Call, input: GetSignatureRequestInput): Promise<MutationAttempt<CancellationQueued>> {
    return cancelIncompleteSignatureRequest(this.client, call, input);
  }
}

/** Remind one signer about an open request. */
export class RemindSignatureRequestOperation implements Mutation<RemindSignatureRequestInput, SignatureRequestStatus> {
  /** Bind the authenticated client. */
  constructor(private readonly client: DropboxSignClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return RemindSignatureRequestDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Remind one signer about an open request. */
  invoke(call: Call, input: RemindSignatureRequestInput): Promise<MutationAttempt<SignatureRequestStatus>> {
    return remindSignatureRequest(this.client, call, input);
  }
}

/** Replace the display name of one signer. */
export class UpdateSignerNameOperation implements Mutation<UpdateSignerNameInput, UpdatedSignerName> {
  /** Bind the authenticated client. */
  constructor(private readonly client: DropboxSignClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return UpdateSignerNameDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Replace the display name of one signer. */
  invoke(call: Call, input: UpdateSignerNameInput): Promise<MutationAttempt<UpdatedSignerName>> {
    return updateSignerName(this.client, call, input);
  }
}

/** List one page of Dropbox Sign templates. */
export class ListTemplatesOperation implements Query<ListTemplatesInput, TemplatesPage> {
  /** Bind the authenticated client. */
  constructor(private readonly client: DropboxSignClient) {}

  /** Return the generated operation contract. */
  definition(): QueryDefinition { return ListTemplatesDefinition; }
  /** List one page of Dropbox Sign templates. */
  invoke(call: Call, input: ListTemplatesInput): Promise<QueryAttempt<TemplatesPage>> {
    return listTemplates(this.client, call, input);
  }
}

/** Read one template and its signer roles. */
export class GetTemplateOperation implements Query<TemplateIdentityInput, TemplateMetadata> {
  /** Bind the authenticated client. */
  constructor(private readonly client: DropboxSignClient) {}

  /** Return the generated operation contract. */
  definition(): QueryDefinition { return GetTemplateDefinition; }
  /** Read one template and its signer roles. */
  invoke(call: Call, input: TemplateIdentityInput): Promise<QueryAttempt<TemplateMetadata>> {
    return getTemplate(this.client, call, input);
  }
}

/** Permanently delete one Dropbox Sign template. */
export class DeleteTemplateOperation implements Mutation<TemplateIdentityInput, DeletedTemplate> {
  /** Bind the authenticated client. */
  constructor(private readonly client: DropboxSignClient) {}

  /** Return the generated operation contract. */
  definition(): MutationDefinition { return DeleteTemplateDefinition; }
  /** Use the Dex call ID across attempts. */
  idempotencyKey(callId: string): string { return callId; }

  /** Permanently delete one Dropbox Sign template. */
  invoke(call: Call, input: TemplateIdentityInput): Promise<MutationAttempt<DeletedTemplate>> {
    return deleteTemplate(this.client, call, input);
  }
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
type PageInput = ListTemplatesInput | ListSignatureRequestsInput;

async function listSignatureRequests(
  client: DropboxSignClient, call: Call, input: ListSignatureRequestsInput,
): Promise<QueryAttempt<SignatureRequestPage>> {
  return readPage(client, call, 'listSignatureRequests', '/signature_request/list', input,
    { requests: [], page: 0, totalPages: 0 }, decodeSignaturePage);
}

async function listTemplates(
  client: DropboxSignClient, call: Call, input: ListTemplatesInput,
): Promise<QueryAttempt<TemplatesPage>> {
  return readPage(client, call, 'listTemplates', '/template/list', input,
    { templates: [], page: 0, totalPages: 0 }, decodeTemplatesPage);
}

async function getTemplate(
  client: DropboxSignClient, call: Call, input: TemplateIdentityInput,
): Promise<QueryAttempt<TemplateMetadata>> {
  const operation = 'getTemplate';
  const empty: TemplateMetadata = { id: '', title: '', signerRoles: [] };
  if (!isValidSignatureRequestID(input.templateId)) return queryBranch(operation, 'defect', empty, 'VALIDATION');
  const result = await client.exchange(call, 'GET', '/template/' + escapePathSegment(input.templateId));
  return readResponse(operation, result, 'found', empty, document => {
    const template = isObject(document) ? decodeTemplate(document.template) : undefined;
    return template?.id === input.templateId ? template : undefined;
  }, true);
}

async function readPage<Output>(
  client: DropboxSignClient, call: Call, operation: string, path: string, input: PageInput,
  empty: Output, decode: (document: unknown) => Output | undefined,
): Promise<QueryAttempt<Output>> {
  const { page = 0, pageSize = 0, query = '' } = input;
  if (!Number.isSafeInteger(page) || page < 0 || !Number.isSafeInteger(pageSize) || pageSize < 0 || pageSize > 100 ||
      !textWithin(query, 1000) || /[\r\n]/.test(query)) return queryBranch(operation, 'defect', empty, 'VALIDATION');
  const params = new URLSearchParams({ page: String(page || 1), page_size: String(pageSize || 20) });
  if (query) params.set('query', query);
  const response = await client.exchange(call, 'GET', `${path}?${params}`);
  return readResponse(operation, response, 'listed', empty, decode);
}

function readResponse<Output>(
  operation: string, response: Exchange, branch: string, empty: Output,
  decode: (document: unknown) => Output | undefined, handlesNotFound = false,
): QueryAttempt<Output> {
  if (response.error === 'credential') return queryBranch(operation, 'defect', empty, 'AUTHENTICATION');
  if (response.error === 'request') return newQueryRetry(failure(operation, 'TRANSPORT'));
  if (temporaryStatus(response.status)) return newQueryRetry(failure(operation, retryKind(response.status)), response.retryAfterMs);
  if (response.status === 404 && handlesNotFound) return queryBranch(operation, 'notFound', empty, 'NOT_FOUND');
  if (response.status !== 200) return queryBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION');
  if (response.error === 'tooLarge') return queryBranch(operation, 'invalidResponse', empty, 'RESPONSE_TOO_LARGE');
  const output = decode(parseJSON(response.body));
  return output ? newQueryBranch(branch, output) : queryBranch(operation, 'invalidResponse', empty, 'PROTOCOL');
}

async function sendSignatureRequest(
  client: DropboxSignClient, call: Call, input: SendSignatureRequestInput,
): Promise<MutationAttempt<SignatureRequestStatus>> {
  if (!input.fileUrls?.length || input.fileUrls.length > 10 || !input.fileUrls.every(publicDocumentURL) ||
      !validSigners(input.signers, false) || !input.title || !validMessage(input)) {
    return mutationBranch('sendSignatureRequest', 'defect', emptyStatus(), 'VALIDATION');
  }
  return limitedAction(client, call, SendSignatureRequestDefinition, '/signature_request/send', 'sent',
    { file_urls: input.fileUrls, ...sendPayload(input, false) }, { confirmsById: true });
}

async function sendSignatureRequestWithTemplate(
  client: DropboxSignClient, call: Call, input: SendSignatureRequestWithTemplateInput,
): Promise<MutationAttempt<SignatureRequestStatus>> {
  if (!input.templateIds?.length || input.templateIds.length > 10 ||
      !input.templateIds.every(isValidSignatureRequestID) || !validSigners(input.signers, true) || !validMessage(input)) {
    return mutationBranch('sendSignatureRequestWithTemplate', 'defect', emptyStatus(), 'VALIDATION');
  }
  return limitedAction(client, call, SendSignatureRequestWithTemplateDefinition, '/signature_request/send_with_template',
    'sent', { template_ids: input.templateIds, ...sendPayload(input, true) }, { confirmsById: true });
}

async function remindSignatureRequest(
  client: DropboxSignClient, call: Call, input: RemindSignatureRequestInput,
): Promise<MutationAttempt<SignatureRequestStatus>> {
  const id = input.signatureRequestId;
  if (!isValidSignatureRequestID(id) || !validEmail(input.emailAddress)) {
    return mutationBranch('remindSignatureRequest', 'defect', emptyStatus(), 'VALIDATION');
  }
  return limitedAction(client, call, RemindSignatureRequestDefinition, '/signature_request/remind/' + escapePathSegment(id),
    'reminded', { email_address: input.emailAddress }, { expectedId: id });
}

async function cancelIncompleteSignatureRequest(
  client: DropboxSignClient, call: Call, input: GetSignatureRequestInput,
): Promise<MutationAttempt<CancellationQueued>> {
  const operation = 'cancelIncompleteSignatureRequest';
  const id = input.signatureRequestId;
  const empty = { signatureRequestId: '', queued: false };
  if (!isValidSignatureRequestID(id)) return mutationBranch(operation, 'defect', empty, 'VALIDATION');
  const result = await client.exchange(call, 'POST', '/signature_request/cancel/' + escapePathSegment(id));
  return repeatableAction(operation, result, 'queued', empty, () => ({ signatureRequestId: id, queued: true }),
    { availabilityOnRateLimit: true });
}

async function deleteTemplate(
  client: DropboxSignClient, call: Call, input: TemplateIdentityInput,
): Promise<MutationAttempt<DeletedTemplate>> {
  const operation = 'deleteTemplate';
  const id = input.templateId;
  const empty = { templateId: '', deleted: false };
  if (!isValidSignatureRequestID(id)) return mutationBranch(operation, 'defect', empty, 'VALIDATION');
  const result = await client.exchange(call, 'POST', '/template/delete/' + escapePathSegment(id));
  return repeatableAction(operation, result, 'deleted', empty, () => ({ templateId: id, deleted: true }),
    { absentIsSuccess: true });
}

async function updateSignerName(
  client: DropboxSignClient, call: Call, input: UpdateSignerNameInput,
): Promise<MutationAttempt<UpdatedSignerName>> {
  const operation = 'updateSignerName';
  const id = input.signatureRequestId;
  const empty = { signatureRequestId: '', updated: false };
  if (!isValidSignatureRequestID(id) || !isValidSignatureRequestID(input.signatureId) || !validSignerName(input.name)) {
    return mutationBranch(operation, 'defect', empty, 'VALIDATION');
  }
  const boundary = randomUUID();
  const parts = Object.entries({ signature_id: input.signatureId, name: input.name })
    .map(([name, value]) => `--${boundary}\r\nContent-Disposition: form-data; name="${name}"\r\n\r\n${value}\r\n`);
  const result = await client.exchange(call, 'POST', '/signature_request/update/' + escapePathSegment(id), {
    contentType: 'multipart/form-data; boundary=' + boundary,
    body: Buffer.from(parts.join('') + `--${boundary}--\r\n`),
  });
  return repeatableAction(operation, result, 'updated', empty, body => {
    const document = parseJSON(body);
    if (!isObject(document) || !isObject(document.signature_request) || document.signature_request.signature_request_id !== id) {
      return undefined;
    }
    return { signatureRequestId: id, updated: true };
  }, { retriesSizeError: true });
}

interface RepeatableStatusPolicy {
  availabilityOnRateLimit?: boolean;
  absentIsSuccess?: boolean;
  retriesSizeError?: boolean;
}

function repeatableAction<Output>(
  operation: string, response: Exchange, branch: string, empty: Output,
  decode: (body: Uint8Array) => Output | undefined, policy: RepeatableStatusPolicy,
): MutationAttempt<Output> {
  const { error, status, body, retryAfterMs } = response;
  if (error === 'credential') return mutationBranch(operation, 'defect', empty, 'AUTHENTICATION');
  if (error === 'request') return retry(operation, 'TRANSPORT');
  if (temporaryStatus(status)) {
    return retry(operation, policy.availabilityOnRateLimit ? 'AVAILABILITY' : retryKind(status), retryAfterMs);
  }
  if (status !== 200 && !(status === 404 && policy.absentIsSuccess)) {
    if (!definiteRefusal(response)) return retry(operation, 'AVAILABILITY', retryAfterMs);
    if (status === 404) return mutationBranch(operation, 'notFound', empty, 'NOT_FOUND');
    return mutationBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION');
  }
  if (policy.retriesSizeError && error === 'tooLarge') return retry(operation, 'RESPONSE_TOO_LARGE', retryAfterMs);
  if (error) return retry(operation, 'TRANSPORT');
  const output = decode(body);
  return output ? newMutationBranch(branch, output) : retry(operation, 'PROTOCOL', retryAfterMs);
}

interface Confirmation {
  confirmsById?: boolean;
  expectedId?: string;
}

async function limitedAction(
  client: DropboxSignClient, call: Call, definition: MutationDefinition, path: string, branch: string,
  payload: object, confirmation: Confirmation,
): Promise<MutationAttempt<SignatureRequestStatus>> {
  const operation = definition.operation.operationId;
  const maxSends = definitionMaxSends(definition);
  let fence: Fence;
  try {
    fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs!, { maxSends });
  } catch {
    return mutationBranch(operation, 'defect', emptyStatus(), 'LOCAL_DEFECT');
  }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return retry(operation, 'AVAILABILITY');
  if (confirmation.confirmsById && decision.marker?.providerId) {
    const result = await readBack(client, call, operation, branch, decision.marker.providerId);
    if (result) return result;
  }
  if (decision.kind === 'readBackRequired') return uncertain(operation);

  let response: Exchange;
  try {
    response = await fence.dispatch(signal => client.exchange(call, 'POST', path,
      { contentType: 'application/json', body: Buffer.from(JSON.stringify(payload)) }, signal));
  } catch {
    return retry(operation, 'AVAILABILITY');
  }
  const priorSends = decision.priorSendUpperBound ?? 0;
  const effectiveCap = maxSends >= 2 ? call.maxSendsOverride ?? maxSends : 1;
  return classifyLimitedAction(operation, fence, response, branch, confirmation, priorSends, priorSends + 1 >= effectiveCap);
}

async function classifyLimitedAction(
  operation: string, fence: Fence, response: Exchange, branch: string, confirmation: Confirmation,
  priorSends: number, atCap: boolean,
): Promise<MutationAttempt<SignatureRequestStatus>> {
  const { error, status, body, retryAfterMs } = response;
  if (error === 'credential') {
    if (priorSends) return retry(operation, 'AVAILABILITY');
    await recordCanResend(fence);
    return mutationBranch(operation, 'defect', emptyStatus(), 'AUTHENTICATION');
  }
  if (status === 429 || status === 503) {
    if (!await recordCanResend(fence)) return retry(operation, 'AVAILABILITY');
    return retry(operation, retryKind(status), retryAfterMs);
  }
  if (error || status === 408 || status >= 500) return retry(operation, 'AVAILABILITY', retryAfterMs);
  if (status !== 200 && status !== 201) {
    if (priorSends || !definiteRefusal(response)) {
      return atCap ? uncertain(operation) : retry(operation, 'AVAILABILITY', retryAfterMs);
    }
    if (!await recordCanResend(fence)) return retry(operation, 'AVAILABILITY');
    return mutationBranch(operation, 'providerRejected', emptyStatus(), 'PROVIDER_REJECTION');
  }
  const document = parseJSON(body);
  const value = isObject(document) ? decodeStatus(document.signature_request, true) : undefined;
  if (!value || (confirmation.expectedId && value.id !== confirmation.expectedId)) return retry(operation, 'PROTOCOL');
  if (confirmation.confirmsById) {
    try {
      await fence.recordProviderId(value.id);
    } catch {
      return retry(operation, 'AVAILABILITY');
    }
  }
  return newMutationBranch(branch, value);
}

async function readBack(
  client: DropboxSignClient, call: Call, operation: string, branch: string, id: string,
): Promise<MutationAttempt<SignatureRequestStatus> | undefined> {
  const response = await client.get(call, id);
  if (response.error || response.status === 429 || response.status >= 500) {
    return retry(operation, 'AVAILABILITY', response.retryAfterMs);
  }
  if (response.status === 404) return undefined;
  const value = response.status === 200 ? decodeSignatureRequest(response.body, id) : undefined;
  return value ? newMutationBranch(branch, value) : retry(operation, 'PROTOCOL');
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
  if (response.error || !refusalStatuses.has(response.status)) return false;
  const document = parseJSON(response.body);
  if (!isObject(document) || 'signature_request' in document || !isObject(document.error)) return false;
  const { error_name: name, error_msg: message } = document.error;
  return typeof name === 'string' && Boolean(name) && typeof message === 'string' && Boolean(message);
}

function sendPayload(input: SendSignatureRequestInput | SendSignatureRequestWithTemplateInput, usesTemplate: boolean) {
  return {
    signers: input.signers!.map(signer => ({
      email_address: signer.emailAddress, name: signer.name, ...(usesTemplate ? { role: signer.role } : {}),
    })),
    ...(input.title ? { title: input.title } : {}),
    ...(input.subject ? { subject: input.subject } : {}),
    ...(input.message ? { message: input.message } : {}),
    ...(input.testMode ? { test_mode: true } : {}),
  };
}

function validMessage(input: SendSignatureRequestInput | SendSignatureRequestWithTemplateInput): boolean {
  return textWithin(input.title ?? '', 255) && textWithin(input.subject ?? '', 255) && textWithin(input.message ?? '', 5000);
}

function validSigners(signers: SignatureRequestSigner[] | null, usesTemplate: boolean): boolean {
  return Boolean(signers?.length && signers.length <= 20 && signers.every(signer =>
    validEmail(signer.emailAddress) && validSignerName(signer.name) &&
    (usesTemplate ? validSignerName(signer.role ?? '') : !signer.role)));
}

function validSignerName(name: string): boolean {
  return Boolean(name) && textWithin(name, 256) && name.trim() === name && !/\p{Cc}/u.test(name);
}

function validEmail(email: string): boolean {
  return textWithin(email, 320) && email.split('@').length === 2 && !/[ \r\n]/.test(email);
}

function textWithin(value: string, size: number): boolean {
  return Buffer.byteLength(value) <= size && !value.includes('\0') && !/\p{Surrogate}/u.test(value);
}

function publicDocumentURL(value: string): boolean {
  try {
    const address = new URL(value);
    const authority = /^https:\/\/([^/?#]+)/i.exec(value)?.[1];
    const host = address.hostname;
    return Boolean(authority) && address.protocol === 'https:' && !authority!.includes(':') && !authority!.includes('@') &&
      !address.search && !address.hash && host.includes('.') && !isIP(host) &&
      !host.endsWith('.local') && !host.endsWith('.internal');
  } catch {
    return false;
  }
}

function decodeSignaturePage(document: unknown): SignatureRequestPage | undefined {
  const pagination = pageParts(document, 'signature_requests');
  if (!pagination) return undefined;
  const { entries, page, totalPages } = pagination;
  const requests: SignatureRequestStatus[] = [];
  for (const entry of entries) {
    const request = decodeStatus(entry);
    if (!request) return undefined;
    requests.push(request);
  }
  return { requests, page, totalPages };
}

function decodeTemplatesPage(document: unknown): TemplatesPage | undefined {
  const pagination = pageParts(document, 'templates');
  if (!pagination) return undefined;
  const { entries, page, totalPages } = pagination;
  const templates: TemplateMetadata[] = [];
  for (const entry of entries) {
    const template = decodeTemplate(entry);
    if (!template) return undefined;
    templates.push(template);
  }
  return { templates, page, totalPages };
}

function pageParts(document: unknown, key: string): { entries: unknown[]; page: number; totalPages: number } | undefined {
  if (!isObject(document) || !isObject(document.list_info)) return undefined;
  const entries = document[key];
  const page = document.list_info.page;
  const totalPages = document.list_info.num_pages ?? 0;
  if (!Array.isArray(entries) || typeof page !== 'number' || !Number.isSafeInteger(page) || page < 1 ||
      typeof totalPages !== 'number' || !Number.isSafeInteger(totalPages) || totalPages < 0) return undefined;
  return { entries, page, totalPages };
}

function decodeStatus(document: unknown, validatesId = false): SignatureRequestStatus | undefined {
  if (!isObject(document)) return undefined;
  const { signature_request_id: id, title, is_complete: isComplete, is_declined: isDeclined, has_error: hasError } = document;
  if (typeof id !== 'string' || !id || (validatesId && !isValidSignatureRequestID(id)) ||
      typeof title !== 'string' || !title.trim() || typeof isComplete !== 'boolean' ||
      typeof isDeclined !== 'boolean' || typeof hasError !== 'boolean') return undefined;
  return { id, title, isComplete, isDeclined, hasError };
}

function decodeTemplate(document: unknown): TemplateMetadata | undefined {
  if (!isObject(document)) return undefined;
  const { template_id: id, title, signer_roles: roles } = document;
  if (!isValidSignatureRequestID(id) || typeof title !== 'string' || !title.trim() || !Array.isArray(roles)) return undefined;
  const signerRoles: string[] = [];
  for (const role of roles as unknown[]) {
    if (!isObject(role) || typeof role.name !== 'string' || !validSignerName(role.name)) return undefined;
    signerRoles.push(role.name);
  }
  return { id, title, signerRoles };
}

function parseJSON(body: Uint8Array): unknown {
  try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; } catch { return undefined; }
}

function temporaryStatus(status: number): boolean {
  return status === 408 || status === 429 || status >= 500;
}

function retryKind(status: number): Failure['kind'] {
  return status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY';
}

function failure(operation: string, kind: Failure['kind']): Failure {
  return { provider: 'dropboxsign', operation, kind, message: `Dropbox Sign ${operation}: ${kind.toLowerCase().replaceAll('_', ' ')}` };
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

function uncertain(operation: string): MutationAttempt<SignatureRequestStatus> {
  return newMutationUncertain(emptyStatus(), failure(operation, 'AVAILABILITY'));
}
