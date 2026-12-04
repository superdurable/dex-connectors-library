// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch,
  newQueryRetry, type Call, type CallID, type Failure, type FailureKind, type IdempotencyKey,
  type Mutation, type MutationAttempt, type MutationDefinition, type Query, type QueryAttempt,
  type QueryDefinition, type ReceiptDraft,
} from '@superdurable/connectors-sdk';
import { BodyTooLargeError, ProviderTransportError, parseRetryAfter, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';

import { CredentialFailure, EncodingFailure, header, isSafeResponseID, openAIFailure, pathEscape, type OpenAIClient } from './client.js';
import { DeleteResponseDefinition, CreateConversationDefinition, RetrieveConversationDefinition, UpdateConversationDefinition, DeleteConversationDefinition, ListFilesDefinition, DeleteFileDefinition } from './generated/definitions.js';
import type { Conversation, ConversationIDRequest, ConversationMessage, CreateConversationRequest, DeleteResponseRequest, DeletedResponse, File, FileIDRequest, FilePage, ListFilesRequest, UpdateConversationRequest } from './generated/models.js';


/** Delete a stored OpenAI response. */
export class DeleteResponseOperation implements Mutation<DeleteResponseRequest, DeletedResponse> {
  /** Bind the provider client. */
  constructor(private readonly client: OpenAIClient) {}

  /** Return the manifest-generated operation definition. */
  definition(): MutationDefinition { return DeleteResponseDefinition; }

  /** Correlate retries through the stable Dex call ID. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Delete a stored OpenAI response. */
  async invoke(call: Call, input: DeleteResponseRequest): Promise<MutationAttempt<DeletedResponse>> {
    return deleteResource(this.client, call, 'deleteResponse', 'responses', input.responseId);
  }
}


/** Create an OpenAI conversation with optional messages and labels. */
export class CreateConversationOperation implements Mutation<CreateConversationRequest, Conversation> {
  /** Bind the provider client. */
  constructor(private readonly client: OpenAIClient) {}

  /** Return the manifest-generated operation definition. */
  definition(): MutationDefinition { return CreateConversationDefinition; }

  /** Correlate retries through the stable Dex call ID. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Create an OpenAI conversation with optional messages and labels. */
  async invoke(call: Call, input: CreateConversationRequest): Promise<MutationAttempt<Conversation>> {
    return createConversation(this.client, call, input);
  }
}


/** Read one stored OpenAI conversation. */
export class RetrieveConversationOperation implements Query<ConversationIDRequest, Conversation> {
  /** Bind the provider client. */
  constructor(private readonly client: OpenAIClient) {}

  /** Return the manifest-generated operation definition. */
  definition(): QueryDefinition { return RetrieveConversationDefinition; }

  /** Read one stored OpenAI conversation. */
  async invoke(call: Call, input: ConversationIDRequest): Promise<QueryAttempt<Conversation>> {
    return retrieveConversation(this.client, call, input);
  }
}


/** Replace the labels on a stored OpenAI conversation. */
export class UpdateConversationOperation implements Mutation<UpdateConversationRequest, Conversation> {
  /** Bind the provider client. */
  constructor(private readonly client: OpenAIClient) {}

  /** Return the manifest-generated operation definition. */
  definition(): MutationDefinition { return UpdateConversationDefinition; }

  /** Correlate retries through the stable Dex call ID. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Replace the labels on a stored OpenAI conversation. */
  async invoke(call: Call, input: UpdateConversationRequest): Promise<MutationAttempt<Conversation>> {
    return updateConversation(this.client, call, input);
  }
}


/** Delete a stored OpenAI conversation. */
export class DeleteConversationOperation implements Mutation<ConversationIDRequest, DeletedResponse> {
  /** Bind the provider client. */
  constructor(private readonly client: OpenAIClient) {}

  /** Return the manifest-generated operation definition. */
  definition(): MutationDefinition { return DeleteConversationDefinition; }

  /** Correlate retries through the stable Dex call ID. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Delete a stored OpenAI conversation. */
  async invoke(call: Call, input: ConversationIDRequest): Promise<MutationAttempt<DeletedResponse>> {
    return deleteResource(this.client, call, 'deleteConversation', 'conversations', input.conversationId, 'conversation.deleted');
  }
}


/** List one bounded page of OpenAI file metadata. */
export class ListFilesOperation implements Query<ListFilesRequest, FilePage> {
  /** Bind the provider client. */
  constructor(private readonly client: OpenAIClient) {}

  /** Return the manifest-generated operation definition. */
  definition(): QueryDefinition { return ListFilesDefinition; }

  /** List one bounded page of OpenAI file metadata. */
  async invoke(call: Call, input: ListFilesRequest): Promise<QueryAttempt<FilePage>> {
    return listFiles(this.client, call, input);
  }
}


/** Delete a stored OpenAI file. */
export class DeleteFileOperation implements Mutation<FileIDRequest, DeletedResponse> {
  /** Bind the provider client. */
  constructor(private readonly client: OpenAIClient) {}

  /** Return the manifest-generated operation definition. */
  definition(): MutationDefinition { return DeleteFileDefinition; }

  /** Correlate retries through the stable Dex call ID. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Delete a stored OpenAI file. */
  async invoke(call: Call, input: FileIDRequest): Promise<MutationAttempt<DeletedResponse>> {
    return deleteResource(this.client, call, 'deleteFile', 'files', input.fileId, 'file');
  }
}


interface Exchange {
  status: number;
  response?: ProviderResponse;
  body?: unknown;
  requestFailure?: Failure;
  readFailure?: FailureKind;
}

const emptyConversation = (): Conversation => ({ id: '', createdAt: 0, metadata: {} });
const emptyDeletion = (): DeletedResponse => ({ id: '', deleted: false });
const emptyFilePage = (): FilePage => ({ files: [], hasMore: false, lastID: '' });
const filePurposes = new Set(['', 'assistants', 'assistants_output', 'batch', 'batch_output', 'fine-tune', 'fine-tune-results', 'vision', 'user_data']);

async function exchange(
  client: OpenAIClient, call: Call, method: string, path: string, payload?: unknown, signal?: AbortSignal,
): Promise<Exchange> {
  const operation = call.operation.operationId;
  const request = await prepareResourceRequest(client, call, method, path, payload);
  if ('kind' in request) return { status: 0, requestFailure: request };
  const headers = { ...request.headers };
  delete request.maxErrorResponseBytes;
  delete headers['X-Client-Request-Id'];
  let response: ProviderResponse;
  try {
    response = await client.sendPreparedRequest({
      ...request, headers, ignoreErrorBodyReadFailure: false,
      ...(signal ? { signal } : {}),
    });
  } catch (error) {
    if (error instanceof BodyTooLargeError || error instanceof ProviderTransportError) {
      const status = error.status ?? 0;
      response = { status, headers: error.headers ?? {}, body: new Uint8Array() };
      const readFailure = error instanceof BodyTooLargeError ? 'RESPONSE_TOO_LARGE' : 'TRANSPORT';
      return { status, response, readFailure };
    }
    return { status: 0, readFailure: 'TRANSPORT' };
  }
  const { status } = response;
  if (operation === 'deleteResponse' && isTransientStatus(status)) return { status, response };
  if (response.body.length > client.maxResponseBytes) return { status, response, readFailure: 'RESPONSE_TOO_LARGE' };
  let body: unknown;
  try { body = JSON.parse(Buffer.from(response.body).toString('utf8')); }
  catch { return { status, response }; }
  if (method !== 'GET' && status >= 200 && status < 300 && isObject(body) && body.error != null) {
    return { status, response, readFailure: 'PROTOCOL' };
  }
  return { status, response, body };
}

async function prepareResourceRequest(client: OpenAIClient, call: Call, method: string, path: string, payload?: unknown) {
  try { return await client.prepareRequest(call, method, path, payload); }
  catch (error) {
    const operation = call.operation.operationId;
    if (error instanceof CredentialFailure) return openAIFailure('AUTHENTICATION', operation, error.message);
    if (error instanceof EncodingFailure) return openAIFailure('VALIDATION', operation, error.message);
    return openAIFailure('LOCAL_DEFECT', operation, 'request could not be built');
  }
}

async function retrieveConversation(client: OpenAIClient, call: Call, input: ConversationIDRequest): Promise<QueryAttempt<Conversation>> {
  const operation = 'retrieveConversation';
  const identifier = input.conversationId;
  if (!isSafeResponseID(identifier)) return queryBranch(operation, 'defect', emptyConversation(), 'VALIDATION', 'conversation ID is invalid');
  const result = await exchange(client, call, 'GET', `/conversations/${identifier}`);
  if (result.requestFailure) return newQueryBranch('defect', emptyConversation(), {}, result.requestFailure);
  if (result.readFailure) return newQueryRetry(openAIFailure('TRANSPORT', operation, 'provider response could not be read'));
  if (isTransientStatus(result.status)) return newQueryRetry(openAIFailure('AVAILABILITY', operation, 'provider is unavailable'), retryAfter(result));
  const receipt = client.receipt(call, result.response, identifier);
  if (result.status === 404) return queryBranch(operation, 'notFound', emptyConversation(), 'NOT_FOUND', 'conversation was not found', receipt);
  if (result.status !== 200) return queryBranch(operation, 'providerRejected', emptyConversation(), 'PROVIDER_REJECTION', 'provider rejected conversation lookup', receipt);
  const conversation = decodeConversation(result.body, identifier);
  return conversation ? newQueryBranch('found', conversation, receipt)
    : queryBranch(operation, 'invalidResponse', emptyConversation(), 'PROTOCOL', 'provider returned invalid conversation', receipt);
}

async function listFiles(client: OpenAIClient, call: Call, input: ListFilesRequest): Promise<QueryAttempt<FilePage>> {
  const operation = 'listFiles';
  const { purpose = '', after = '', limit = 0 } = input;
  if (!filePurposes.has(purpose) || after && !isSafeResponseID(after) || !Number.isSafeInteger(limit) || limit < 0 || limit > 100) {
    return queryBranch(operation, 'defect', emptyFilePage(), 'VALIDATION', 'file page parameters are invalid');
  }
  const query = new URLSearchParams({ limit: String(limit || 100) });
  if (after) query.set('after', after);
  if (purpose) query.set('purpose', purpose);
  query.sort();
  const result = await exchange(client, call, 'GET', `/files?${query}`);
  if (result.requestFailure) return newQueryBranch('defect', emptyFilePage(), {}, result.requestFailure);
  if (result.readFailure || isTransientStatus(result.status)) return newQueryRetry(openAIFailure('AVAILABILITY', operation, 'file list is unavailable'), retryAfter(result));
  const receipt = client.receipt(call, result.response);
  if (result.status !== 200) return queryBranch(operation, 'providerRejected', emptyFilePage(), 'PROVIDER_REJECTION', 'provider rejected file list', receipt);
  const page = decodeFilePage(result.body);
  return page ? newQueryBranch('found', page, receipt)
    : queryBranch(operation, 'invalidResponse', emptyFilePage(), 'PROTOCOL', 'provider returned invalid file page', receipt);
}

async function updateConversation(client: OpenAIClient, call: Call, input: UpdateConversationRequest): Promise<MutationAttempt<Conversation>> {
  const operation = 'updateConversation';
  const identifier = input.conversationId;
  if (!isSafeResponseID(identifier) || !isValidMetadata(input.metadata)) {
    return mutationBranch(operation, 'defect', emptyConversation(), 'VALIDATION', 'conversation ID or metadata is invalid');
  }
  return safeWrite(client, call, operation, 'POST', `/conversations/${identifier}`, identifier, 'updated', emptyConversation(),
    body => decodeConversation(body, identifier), { metadata: input.metadata ?? null });
}

async function deleteResource(
  client: OpenAIClient, call: Call, operation: string, collection: string, identifier: string, wireObject = '',
): Promise<MutationAttempt<DeletedResponse>> {
  if (!isSafeResponseID(identifier)) return mutationBranch(operation, 'defect', emptyDeletion(), 'VALIDATION', 'OpenAI resource ID is invalid');
  return safeWrite(client, call, operation, 'DELETE', `/${collection}/${identifier}`, identifier, 'deleted', emptyDeletion(),
    body => decodeDeletion(body, identifier, wireObject));
}

async function safeWrite<Output>(
  client: OpenAIClient, call: Call, operation: string, method: string, path: string, identifier: string,
  happyBranch: string, empty: Output, decode: (body: unknown) => Output | undefined, payload?: unknown,
): Promise<MutationAttempt<Output>> {
  const result = await exchange(client, call, method, path, payload);
  if (result.requestFailure) return newMutationBranch('defect', empty, {}, result.requestFailure);
  if (isTransientStatus(result.status)) {
    const kind = operation === 'deleteResponse' && result.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY';
    return mutationRetry(operation, kind, 'provider outcome could not be confirmed', retryAfter(result));
  }
  if (result.readFailure) {
    const kind = operation === 'deleteResponse' ? result.readFailure : 'AVAILABILITY';
    const delay = operation === 'deleteResponse' ? 0 : retryAfter(result);
    return mutationRetry(operation, kind, 'provider outcome could not be confirmed', delay);
  }
  const receipt = client.receipt(call, result.response, identifier);
  if (result.status !== 200) {
    if (!isDefiniteRefusal(result)) return mutationRetry(operation, 'TRANSPORT', 'provider outcome is unknown', retryAfter(result));
    if (result.status === 404) return mutationBranch(operation, 'notFound', empty, 'NOT_FOUND', 'OpenAI resource was not found', receipt);
    return mutationBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION', 'provider rejected the write', receipt);
  }
  const output = decode(result.body);
  return output === undefined ? mutationRetry(operation, 'PROTOCOL', 'provider returned an invalid write receipt')
    : newMutationBranch(happyBranch, output, receipt);
}

async function createConversation(client: OpenAIClient, call: Call, input: CreateConversationRequest): Promise<MutationAttempt<Conversation>> {
  const operation = 'createConversation';
  const empty = emptyConversation();
  if (!isValidMetadata(input.metadata) || !areValidItems(input.items ?? [])) {
    return mutationBranch(operation, 'defect', empty, 'VALIDATION', 'conversation messages or metadata are invalid');
  }
  const maxSends = call.maxSendsOverride ?? definitionMaxSends(CreateConversationDefinition);
  let fence: Fence;
  try { fence = newFence(call, CreateConversationDefinition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
  catch { return mutationBranch(operation, 'defect', empty, 'LOCAL_DEFECT', 'dispatch fence could not be constructed'); }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return mutationRetry(operation, 'AVAILABILITY', 'dispatch checkpoint is unreadable');
  const priorSends = decision.priorSendUpperBound ?? 0;
  const hasReachedCap = decision.kind === 'readBackRequired' || priorSends >= maxSends;
  const providerId = decision.marker?.providerId;
  if (providerId) {
    const read = await exchange(client, call, 'GET', `/conversations/${pathEscape(providerId)}`);
    const conversation = read.status === 200 && decodeConversation(read.body, providerId);
    if (conversation) return newMutationBranch('created', conversation, client.receipt(call, read.response, providerId));
    if (read.readFailure || read.status === 429 || read.status >= 500) {
      return mutationRetry(operation, 'AVAILABILITY', 'conversation read-back is unavailable', retryAfter(read));
    }
    const message = 'created conversation could not be confirmed';
    if (hasReachedCap) return newMutationUncertain(empty, openAIFailure('TRANSPORT', operation, message), client.receipt(call, read.response, providerId));
    return mutationRetry(operation, 'TRANSPORT', message);
  }
  if (hasReachedCap) return newMutationUncertain(empty, openAIFailure('TRANSPORT', operation, 'possible sends reached the configured cap without a conversation ID'));
  const payload = { items: input.items ?? null, metadata: input.metadata ?? null };
  try {
    const result = await fence.dispatch(signal => exchange(client, call, 'POST', '/conversations', payload, signal));
    if (result.requestFailure) {
      if (priorSends) return mutationRetry(operation, 'AUTHENTICATION', 'credentials are unavailable for resend');
      await fence.recordNotSent();
      return newMutationBranch('defect', empty, {}, result.requestFailure);
    }
    if (result.status === 429 || result.status === 503) {
      await fence.recordCanResend();
      return mutationRetry(operation, 'AVAILABILITY', 'provider requested a retry', retryAfter(result));
    }
    const isFinalSend = priorSends + 1 >= maxSends;
    if (result.readFailure || result.status !== 200 && !isDefiniteRefusal(result)) {
      if (isFinalSend) return newMutationUncertain(empty, openAIFailure('TRANSPORT', operation, 'possible sends reached the configured cap'));
      return mutationRetry(operation, 'AVAILABILITY', 'provider outcome is unknown');
    }
    const receipt = client.receipt(call, result.response);
    if (result.status !== 200) {
      if (priorSends) {
        const message = 'an earlier send may have created a conversation';
        if (isFinalSend) return newMutationUncertain(empty, openAIFailure('TRANSPORT', operation, message), receipt);
        return mutationRetry(operation, 'TRANSPORT', message);
      }
      await fence.recordCanResend();
      return mutationBranch(operation, 'providerRejected', empty, 'PROVIDER_REJECTION', 'provider rejected conversation creation', receipt);
    }
    const conversation = decodeConversation(result.body);
    if (!conversation) {
      const message = 'provider returned invalid conversation data';
      if (isFinalSend) return newMutationUncertain(empty, openAIFailure('PROTOCOL', operation, message), receipt);
      return mutationRetry(operation, 'PROTOCOL', message);
    }
    try { await fence.recordProviderId(conversation.id); }
    catch { /* The provider already confirmed creation. */ }
    return newMutationBranch('created', conversation, client.receipt(call, result.response, conversation.id));
  } catch { return mutationRetry(operation, 'AVAILABILITY', 'dispatch checkpoint could not be saved'); }
}

function queryBranch<Output>(
  operation: string, branch: string, empty: Output, kind: FailureKind, message: string, receipt?: ReceiptDraft,
): QueryAttempt<Output> {
  return newQueryBranch(branch, empty, receipt, openAIFailure(kind, operation, message));
}

function mutationBranch<Output>(
  operation: string, branch: string, empty: Output, kind: FailureKind, message: string, receipt?: ReceiptDraft,
): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, receipt, openAIFailure(kind, operation, message));
}

function mutationRetry<Output>(operation: string, kind: FailureKind, message: string, delay = 0): MutationAttempt<Output> {
  return newMutationRetry(openAIFailure(kind, operation, message), delay);
}

function isTransientStatus(status: number): boolean { return status === 408 || status === 429 || status >= 500; }
function retryAfter(result: Exchange): number { return parseRetryAfter(header(result.response, 'retry-after')); }

function isDefiniteRefusal({ status, body }: Exchange): boolean {
  return [400, 401, 403, 404, 411, 413, 414, 415, 422].includes(status) && isObject(body) && !Object.hasOwn(body, 'id')
    && isObject(body.error) && typeof body.error.message === 'string' && body.error.message.trim().length > 0;
}

function isValidMetadata(metadata: Record<string, string> | null | undefined): boolean {
  if (metadata == null) return true;
  if (!isObject(metadata)) return false;
  const entries = Object.entries(metadata);
  return entries.length <= 16 && entries.every(([key, value]) => hasUTF8Length(key, 1, 64) && hasUTF8Length(value, 0, 512));
}

function areValidItems(items: ConversationMessage[]): boolean {
  return Array.isArray(items) && items.length <= 20 && items.every(item =>
    item?.type === 'message' && ['user', 'assistant', 'system', 'developer'].includes(item.role)
      && hasUTF8Length(item.content, 1, 65_536) && item.content.trim().length > 0);
}

function hasUTF8Length(value: unknown, minimum: number, maximum: number): boolean {
  if (typeof value !== 'string') return false;
  const encoded = Buffer.from(value, 'utf8');
  return encoded.length >= minimum && encoded.length <= maximum && encoded.toString('utf8') === value;
}

function decodeConversation(body: unknown, identifier = ''): Conversation | undefined {
  if (!isObject(body) || body.object !== 'conversation' || typeof body.id !== 'string' || !isSafeResponseID(body.id)
      || identifier && identifier !== body.id || !isPositiveInteger(body.created_at)) return undefined;
  const metadata = body.metadata;
  if (metadata == null) return { id: body.id, createdAt: body.created_at, metadata: {} };
  if (!isObject(metadata)) return undefined;
  const labels: Array<[string, string]> = [];
  for (const [key, value] of Object.entries(metadata)) {
    if (value !== null && typeof value !== 'string') return undefined;
    labels.push([key, value ?? '']);
  }
  return { id: body.id, createdAt: body.created_at, metadata: Object.fromEntries(labels) };
}

function decodeDeletion(body: unknown, identifier: string, wireObject: string): DeletedResponse | undefined {
  if (!isObject(body) || body.id !== identifier || body.deleted !== true || wireObject && body.object !== wireObject) return undefined;
  return { id: identifier, deleted: true };
}

function decodeFilePage(body: unknown): FilePage | undefined {
  if (!isObject(body) || body.object !== 'list' || !Array.isArray(body.data)) return undefined;
  const hasMore = body.has_more ?? false;
  const lastID = body.last_id ?? '';
  if (typeof hasMore !== 'boolean' || typeof lastID !== 'string' || hasMore && !isSafeResponseID(lastID)) return undefined;
  const files: File[] = [];
  for (const value of body.data) {
    const file = decodeFile(value);
    if (!file) return undefined;
    files.push(file);
  }
  return { files, hasMore, lastID };
}

function decodeFile(body: unknown): File | undefined {
  if (!isObject(body) || body.object !== 'file' || typeof body.id !== 'string' || !isSafeResponseID(body.id)
      || typeof body.filename !== 'string' || !body.filename || !isPositiveInteger(body.created_at)) return undefined;
  const purpose = body.purpose ?? '';
  const size = body.bytes;
  if (typeof purpose !== 'string' || size != null && (typeof size !== 'number' || !Number.isSafeInteger(size) || size < 0)) return undefined;
  return { id: body.id, filename: body.filename, purpose, createdAt: body.created_at, ...(size != null ? { bytes: size } : {}) };
}

function isPositiveInteger(value: unknown): value is number {
  return typeof value === 'number' && Number.isSafeInteger(value) && value > 0;
}

function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}
