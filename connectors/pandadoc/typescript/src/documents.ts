// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { isIP } from 'node:net';
import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type Query, type QueryAttempt,
} from '@superdurable/connectors-sdk';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import {
  CreateDocumentDefinition, DeleteDocumentDefinition, ListDocumentsDefinition, SendDocumentDefinition, UpdateDocumentDefinition,
} from './generated/definitions.js';
import type {
  CreateDocumentInput, DeleteDocumentInput, DocumentAction, DocumentPage, DocumentRecipient, DocumentStatus,
  ListDocumentsInput, SendDocumentInput, UpdateDocumentInput,
} from './generated/models.js';
import { documentPath, isValidDocumentID, type Exchange, type PandaDocClient, type PreparedDocumentRequest } from './client.js';

const noAction = (): DocumentAction => ({ documentId: '' });
const noDocument = (): DocumentStatus => ({ id: '', name: '', status: '' });
const definiteStatuses = [400, 401, 403, 404, 411, 413, 414, 415, 422];

/** Search one page of document identities and status values. */
export class ListDocumentsOperation implements Query<ListDocumentsInput, DocumentPage> {
  /** Bind the PandaDoc client. */ constructor(private readonly client: PandaDocClient) { if (!client) throw new TypeError('PandaDoc client is required'); }
  /** Return the generated list contract. */ definition() { return ListDocumentsDefinition; }
  /** Search one page by document name or reference number. */
  async invoke(call: Call, input: ListDocumentsInput): Promise<QueryAttempt<DocumentPage>> {
    const operation = 'listDocuments';
    const { count: rawCount = 0, page: rawPage = 0, query = '' } = input;
    const count = rawCount === 0 ? 50 : rawCount;
    const page = rawPage === 0 ? 1 : rawPage;
    if (!Number.isSafeInteger(count) || !Number.isSafeInteger(page) || count < 1 || count > 100 || page < 1 || !boundedText(query, 256))
      return listBranch('defect', 'VALIDATION', 'count, page, or search query is invalid');
    const params = new URLSearchParams({ count: String(count), page: String(page), ...(query && { q: query }) });
    const response = await this.client.request(call, 'GET', '/documents?' + params);
    const { status, error, retryAfterMs } = response;
    if (error === 'credential') return listBranch('defect', 'AUTHENTICATION', 'connection credentials are invalid');
    if (error === 'request') return newQueryRetry(failure(operation, 'TRANSPORT', 'provider request failed'));
    if (status === 429 || status === 408 || status >= 500)
      return newQueryRetry(failure(operation, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'provider is unavailable'), retryAfterMs);
    if (status !== 200) return listBranch('providerRejected', 'PROVIDER_REJECTION', 'provider rejected the request');
    if (error === 'tooLarge') return listBranch('invalidResponse', 'RESPONSE_TOO_LARGE', 'provider response was too large');
    if (error) return newQueryRetry(failure(operation, 'TRANSPORT', 'provider response was interrupted'));
    try { return newQueryBranch('listed', documentPage(response.body)); }
    catch { return listBranch('invalidResponse', 'PROTOCOL', 'document page was malformed'); }
  }
}

/** Set a draft document's name to an absolute value. */
export class UpdateDocumentOperation implements Mutation<UpdateDocumentInput, DocumentAction> {
  /** Bind the PandaDoc client. */ constructor(private readonly client: PandaDocClient) { if (!client) throw new TypeError('PandaDoc client is required'); }
  /** Return the generated update contract. */ definition() { return UpdateDocumentDefinition; }
  /** Use the stable Dex call identity. */ idempotencyKey(callId: string): string { return callId; }
  /** Replace the draft name. */
  async invoke(call: Call, input: UpdateDocumentInput): Promise<MutationAttempt<DocumentAction>> {
    const operation = 'updateDocument';
    const { documentId, name } = input;
    if (!isValidDocumentID(documentId) || !name.trim() || !boundedText(name, 256))
      return writeBranch(operation, 'defect', noAction(), 'VALIDATION', 'document ID and bounded name are required');
    const request = await this.client.prepare(call, 'PATCH', documentPath(documentId), { name });
    return safeWrite(request, operation, documentId, 'updated');
  }
}

/** Delete a document and accept a provider-confirmed absence. */
export class DeleteDocumentOperation implements Mutation<DeleteDocumentInput, DocumentAction> {
  /** Bind the PandaDoc client. */ constructor(private readonly client: PandaDocClient) { if (!client) throw new TypeError('PandaDoc client is required'); }
  /** Return the generated delete contract. */ definition() { return DeleteDocumentDefinition; }
  /** Use the stable Dex call identity. */ idempotencyKey(callId: string): string { return callId; }
  /** Delete by provider ID. */
  async invoke(call: Call, input: DeleteDocumentInput): Promise<MutationAttempt<DocumentAction>> {
    const operation = 'deleteDocument';
    if (!isValidDocumentID(input.documentId)) return writeBranch(operation, 'defect', noAction(), 'VALIDATION', 'document ID is required');
    const request = await this.client.prepare(call, 'DELETE', documentPath(input.documentId));
    return safeWrite(request, operation, input.documentId, 'deleted');
  }
}

/** Create a document using a stable call marker for read-back. */
export class CreateDocumentOperation implements Mutation<CreateDocumentInput, DocumentStatus> {
  /** Bind the PandaDoc client. */ constructor(private readonly client: PandaDocClient) { if (!client) throw new TypeError('PandaDoc client is required'); }
  /** Return the generated create contract. */ definition() { return CreateDocumentDefinition; }
  /** Use the stable call ID as the metadata marker. */ idempotencyKey(callId: string): string { return callId; }
  /** Create or confirm one document for the same call. */
  async invoke(call: Call, input: CreateDocumentInput): Promise<MutationAttempt<DocumentStatus>> {
    const operation = 'createDocument';
    const { name, templateId, recipients } = input;
    if (!isValidDocumentID(templateId) || !name.trim() || !boundedText(name, 256) || !recipients?.length)
      return writeBranch(operation, 'defect', noDocument(), 'VALIDATION', 'template ID, name, and recipients are required');
    if (!recipients.every(validRecipient))
      return writeBranch(operation, 'defect', noDocument(), 'VALIDATION', 'each recipient needs an email and template role');
    const key = call.idempotencyKey ?? '';
    const payload = { name, recipients, template_uuid: templateId, metadata: { dex_call_id: key } };
    return limitedWrite(this.client, call, this.definition(), '/documents', payload, 'created', noDocument(),
      createdDocument, this.readBack.bind(this, call, key));
  }

  private async readBack(call: Call, key: string): Promise<DocumentStatus | undefined> {
    const params = new URLSearchParams({ count: '2', metadata_dex_call_id: key, page: '1' });
    const response = await this.client.request(call, 'GET', '/documents?' + params);
    if (response.status !== 200 || response.error) return undefined;
    try {
      const results = documentPage(response.body).results;
      const first = results?.[0];
      return results?.length === 1 && first?.id ? first : undefined;
    } catch { return undefined; }
  }
}

/** Send a draft with a durable cap on possible notifications. */
export class SendDocumentOperation implements Mutation<SendDocumentInput, DocumentAction> {
  /** Bind the PandaDoc client. */ constructor(private readonly client: PandaDocClient) { if (!client) throw new TypeError('PandaDoc client is required'); }
  /** Return the generated send contract. */ definition() { return SendDocumentDefinition; }
  /** Use the stable local checkpoint identity. */ idempotencyKey(callId: string): string { return callId; }
  /** Accept a send only after a complete empty 204 response. */
  async invoke(call: Call, input: SendDocumentInput): Promise<MutationAttempt<DocumentAction>> {
    const operation = 'sendDocument';
    const { documentId, subject = '', message = '', silent = false } = input;
    if (!isValidDocumentID(documentId) || !boundedText(subject, 256) || !boundedText(message, 4096))
      return writeBranch(operation, 'defect', noAction(), 'VALIDATION', 'document ID, subject, or message is invalid');
    return limitedWrite(this.client, call, this.definition(), documentPath(documentId) + '/send',
      { subject, message, silent }, 'sent', noAction(), sentDocument.bind(undefined, documentId));
  }
}

function boundedText(value: string, maximum: number): boolean {
  return Buffer.byteLength(value) <= maximum && Buffer.from(value).toString() === value;
}

function validRecipient({ email, role }: DocumentRecipient): boolean {
  if (!role.trim() || Buffer.from(role).toString() !== role || Buffer.from(email).toString() !== email) return false;
  const separator = email.indexOf('@');
  if (separator < 1 || !dotAtom(email.slice(0, separator))) return false;
  const domain = email.slice(separator + 1);
  if (domain.startsWith('[') && domain.endsWith(']') && !domain.includes('%')) return isIP(domain.slice(1, -1)) !== 0;
  return dotAtom(domain);
}
function dotAtom(value: string): boolean {
  return value.split('.').every(part => part && [...part].every(character => {
    const code = character.codePointAt(0)!;
    return code >= 128 || code >= 33 && code <= 126 && !'()<>[]:;@\\,"'.includes(character);
  }));
}
function object(value: unknown): Record<string, unknown> {
  if (typeof value !== 'object' || value === null || Array.isArray(value)) throw new TypeError('provider JSON must be an object');
  return value as Record<string, unknown>;
}
function text(value: unknown): string {
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError('provider JSON field is invalid');
  return value;
}
function decodeDocument(value: unknown): DocumentStatus {
  const document = object(value);
  return { id: text(document.id), name: text(document.name), status: text(document.status) };
}
function documentPage(body: Uint8Array): DocumentPage {
  const document = object(JSON.parse(Buffer.from(body).toString()));
  const count = document.count ?? 0;
  if (!Array.isArray(document.results) || !Number.isSafeInteger(count)) throw new TypeError('document page is invalid');
  return { results: document.results.map(decodeDocument), count: count as number };
}
function createdDocument(response: Exchange): DocumentStatus {
  const value = object(JSON.parse(Buffer.from(response.body).toString()));
  const document = decodeDocument(value);
  if (!document.id || value.error != null) throw new TypeError('document creation receipt is contradictory');
  return document;
}
function sentDocument(documentId: string, response: Exchange): DocumentAction {
  if (response.status !== 204 || response.body.length) throw new TypeError('send receipt is unconfirmed');
  return { documentId };
}
function definiteRefusal(response: Exchange): boolean {
  if (response.error || !definiteStatuses.includes(response.status)) return false;
  try {
    const document = object(JSON.parse(Buffer.from(response.body).toString()));
    return !text(document.id) && !!text(object(document.error).message).trim();
  } catch { return false; }
}

async function safeWrite(
  request: PreparedDocumentRequest | undefined, operation: string, documentId: string, success: string,
): Promise<MutationAttempt<DocumentAction>> {
  if (!request) return writeBranch(operation, 'defect', noAction(), 'AUTHENTICATION', 'connection credentials are invalid');
  const response = await request();
  const { status, error, retryAfterMs } = response;
  if (status === 429) return writeRetry(operation, 'RATE_LIMIT', 'provider rate limited the request', retryAfterMs);
  if (error === 'request' || status === 408 || status >= 500)
    return writeRetry(operation, 'AVAILABILITY', 'provider update outcome is unknown', retryAfterMs);
  if (status === 404 && definiteRefusal(response)) return success === 'deleted' ?
    newMutationBranch(success, { documentId }) : writeBranch(operation, 'notFound', noAction(), 'NOT_FOUND', 'document was not found');
  if (status !== 204) return definiteRefusal(response) ?
    writeBranch(operation, 'providerRejected', noAction(), 'PROVIDER_REJECTION', 'provider rejected the document action') :
    writeRetry(operation, 'TRANSPORT', 'document action outcome is unknown', retryAfterMs);
  if (error || response.body.length) return writeRetry(operation, 'PROTOCOL', 'document action receipt is unreadable or contradictory');
  return newMutationBranch(success, { documentId });
}

async function limitedWrite<Output>(
  client: PandaDocClient, call: Call, definition: MutationDefinition, path: string, payload: object, success: string,
  zero: Output, decode: (response: Exchange) => Output, readBack?: () => Promise<Output | undefined>,
): Promise<MutationAttempt<Output>> {
  const operation = definition.operation.operationId;
  const maxSends = call.maxSendsOverride ?? definitionMaxSends(definition);
  let fence: Fence;
  try { fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
  catch { return writeBranch(operation, 'defect', zero, 'LOCAL_DEFECT', 'dispatch fence could not be constructed'); }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return writeRetry(operation, 'AVAILABILITY', 'dispatch checkpoint is unreadable');
  if (decision.kind === 'readBackRequired' || decision.kind === 'readBackThenResendAllowed') {
    const recovered = await readBack?.();
    if (recovered !== undefined) return newMutationBranch(success, recovered);
    if (decision.kind === 'readBackRequired') return unknownWrite(operation, zero, false);
  }
  const prior = decision.priorSendUpperBound ?? 0;
  const prepared = await client.prepare(call, 'POST', path, payload);
  if (!prepared) {
    if (prior) return writeRetry(operation, 'AUTHENTICATION', 'credentials are unavailable for read-back or resend');
    try { await fence.recordNotSent(); }
    catch (error) {
      if (!(error instanceof CheckpointError)) throw error;
      return writeRetry(operation, 'AVAILABILITY', 'no-send checkpoint failed');
    }
    return writeBranch(operation, 'defect', zero, 'AUTHENTICATION', 'connection credentials are invalid');
  }
  let response: Exchange;
  try { response = await fence.dispatch(prepared); }
  catch (error) {
    if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError ||
        error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError))
      return writeRetry(operation, 'AVAILABILITY', 'provider request could not be checkpointed');
    throw error;
  }
  return limitedResponse(fence, operation, response, zero, success, decode, prior, prior + 1 < maxSends || !!readBack);
}

async function limitedResponse<Output>(
  fence: Fence, operation: string, response: Exchange, zero: Output, success: string, decode: (response: Exchange) => Output,
  prior: number, canRetry: boolean,
): Promise<MutationAttempt<Output>> {
  const { status, error, retryAfterMs } = response;
  if (error === 'request' || !status) return unknownWrite(operation, zero, canRetry);
  if (status === 429 || status === 503) {
    if (!await recordResend(fence)) return writeRetry(operation, 'AVAILABILITY', 'retry checkpoint failed');
    return writeRetry(operation, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'provider asked to retry the write', retryAfterMs);
  }
  if (status >= 500 || status === 408) return unknownWrite(operation, zero, canRetry);
  if (status < 200 || status >= 300) {
    if (prior || !definiteRefusal(response)) return unknownWrite(operation, zero, canRetry);
    if (!await recordResend(fence)) return writeRetry(operation, 'AVAILABILITY', 'refusal checkpoint failed');
    return status === 404 && operation === 'sendDocument' ?
      writeBranch(operation, 'notFound', zero, 'NOT_FOUND', 'document was not found') :
      writeBranch(operation, 'providerRejected', zero, 'PROVIDER_REJECTION', 'provider rejected the write');
  }
  if (error) return unknownWrite(operation, zero, canRetry);
  try { return newMutationBranch(success, decode(response)); }
  catch { return unknownWrite(operation, zero, canRetry); }
}

async function recordResend(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); }
  catch (error) {
    if (error instanceof CheckpointError) return false;
    throw error;
  }
  return true;
}
function failure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { operation, kind, message, provider: 'pandadoc' };
}
function listBranch(branch: string, kind: Failure['kind'], message: string): QueryAttempt<DocumentPage> {
  return newQueryBranch(branch, { results: [], count: 0 }, {}, failure('listDocuments', kind, message));
}
function writeBranch<Output>(operation: string, branch: string, zero: Output, kind: Failure['kind'], message: string): MutationAttempt<Output> {
  return newMutationBranch(branch, zero, {}, failure(operation, kind, message));
}
function writeRetry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind, message), delay);
}
function unknownWrite<Output>(operation: string, zero: Output, canRetry: boolean): MutationAttempt<Output> {
  return canRetry ? writeRetry(operation, 'TRANSPORT', 'provider write outcome is unknown') :
    newMutationUncertain(zero, failure(operation, 'TRANSPORT', 'provider write may have succeeded'));
}
