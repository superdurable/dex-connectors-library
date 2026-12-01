// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, type Mutation, type MutationAttempt, newQueryBranch, newQueryRetry, type Call, type Failure, type Query, type QueryAttempt } from '@superdurable/connectors-sdk';
import { newFence } from '@superdurable/connectors-sdk/singledispatch';
import { BodyTooLargeError, MaxErrorBodyBytes, ProviderTransportError, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { z } from 'zod';
import { GeminiClient, GeminiCredentialError } from './client.js';
import { CreateFileSearchStoreDefinition, DeleteFileSearchStoreDefinition, GetFileSearchStoreDefinition, ListFileSearchStoresDefinition } from './generated/definitions.js';
import type { CreateFileSearchStoreInput, DeleteFileSearchStoreInput, DeleteFileSearchStoreOutput, GetFileSearchStoreInput, ListFileSearchStoresInput, FileSearchStore, FileSearchStoresPage } from './generated/models.js';

const validName = (name: string) => /^fileSearchStores\/[a-z0-9-]{1,40}$/.test(name) && !/[\r\n]/.test(name);
const validToken = (token: string) => Buffer.byteLength(token) <= 4096 && !/[\r\n]/.test(token);
const storeSchema = z.object({
  name: z.string().refine(validName),
  displayName: z.string().nullish(),
  embeddingModel: z.string().nullish(),
  createTime: z.string().nullish(),
}).transform(store => ({
  name: store.name,
  ...(store.displayName ? { displayName: store.displayName } : {}),
  ...(store.embeddingModel ? { embeddingModel: store.embeddingModel } : {}),
  ...(store.createTime ? { createTime: store.createTime } : {}),
}));
const pageSchema = z.object({
  fileSearchStores: z.array(storeSchema).nullish(),
  nextPageToken: z.string().refine(validToken).nullish(),
});

function failure(kind: Failure['kind'], message: string): Failure {
  return { kind, provider: 'gemini', operation: 'fileSearchStores', message };
}

async function readStore<T>(client: GeminiClient, call: Call, path: string, empty: T, branch: string,
  decode: (body: unknown) => T): Promise<QueryAttempt<T>> {
  let response: ProviderResponse;
  try { response = await client.readStores(call, path); }
  catch (error) {
    if (error instanceof GeminiCredentialError) return newQueryBranch('defect', empty, {}, failure('AUTHENTICATION', 'Gemini credentials are unavailable'));
    if (!(error instanceof BodyTooLargeError)) return newQueryRetry(failure('TRANSPORT', 'Gemini store request failed before a response was received'));
    if (error.status === undefined || (error.status >= 200 && error.status < 300))
      return newQueryBranch('invalidResponse', empty, {}, failure('RESPONSE_TOO_LARGE', 'Gemini store response exceeded the configured limit'));
    response = { status: error.status, headers: {}, body: new Uint8Array() };
  }
  const status = response.status;
  if (status >= 200 && status < 300 && response.body.length > client.maxResponseBytes)
    return newQueryBranch('invalidResponse', empty, {}, failure('RESPONSE_TOO_LARGE', 'Gemini store response exceeded the configured limit'));
  if (status === 404 && branch === 'found') return newQueryBranch('notFound', empty, {}, failure('NOT_FOUND', 'Gemini file search store was not found'));
  if (status === 408 || status === 429 || status >= 500) return newQueryRetry(failure('AVAILABILITY', 'Gemini store request is temporarily unavailable'));
  if (status !== 200) return newQueryBranch('providerRejected', empty, {}, failure('PROVIDER_REJECTION', `Gemini rejected the store request with HTTP ${status}`));
  try { return newQueryBranch(branch, decode(JSON.parse(Buffer.from(response.body).toString('utf8')) as unknown), {}); }
  catch { return newQueryBranch('invalidResponse', empty, {}, failure('PROTOCOL', 'Gemini returned invalid file search store JSON')); }
}

/** Read one page of stores, preserving the opaque cursor returned by Gemini. */
export class ListFileSearchStoresOperation implements Query<ListFileSearchStoresInput, FileSearchStoresPage> {
  /** Bind the validated Gemini client. */
  constructor(private readonly client: GeminiClient) {}
  /** Return the manifest operation and branches. */
  definition() { return ListFileSearchStoresDefinition; }
  /** Omitted page size uses Gemini's default. Positive sizes range from one to twenty. */
  async invoke(call: Call, input: ListFileSearchStoresInput): Promise<QueryAttempt<FileSearchStoresPage>> {
    const size = input.pageSize ?? 0, token = input.pageToken ?? '';
    const empty: FileSearchStoresPage = { fileSearchStores: [] };
    if (!Number.isInteger(size) || size < 0 || size > 20 || !validToken(token))
      return newQueryBranch('defect', empty, {}, failure('VALIDATION', 'file search store page input is invalid'));
    const query = new URLSearchParams();
    if (size) query.set('pageSize', String(size));
    if (token) query.set('pageToken', token);
    return readStore(this.client, call, '/fileSearchStores' + (query.size ? '?' + query.toString() : ''), empty, 'listed', body => {
      const page = pageSchema.parse(body ?? {});
      return { fileSearchStores: page.fileSearchStores ?? [], ...(page.nextPageToken ? { nextPageToken: page.nextPageToken } : {}) };
    });
  }
}

/** Read one named Gemini File Search store. */
export class GetFileSearchStoreOperation implements Query<GetFileSearchStoreInput, FileSearchStore> {
  /** Bind the validated Gemini client. */
  constructor(private readonly client: GeminiClient) {}
  /** Return the manifest operation and branches. */
  definition() { return GetFileSearchStoreDefinition; }
  /** Return the selected store or the notFound branch for a missing resource. */
  async invoke(call: Call, input: GetFileSearchStoreInput): Promise<QueryAttempt<FileSearchStore>> {
    const empty = { name: '' };
    if (!validName(input.name)) return newQueryBranch('defect', empty, {}, failure('VALIDATION', 'file search store name is invalid'));
    return readStore(this.client, call, '/' + input.name, empty, 'found', body => {
      const store = storeSchema.parse(body);
      if (store.name !== input.name) throw new TypeError('Unexpected store identity');
      return store;
    });
  }
}

const definiteStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const refusalSchema = z.strictObject({ error: z.object({ code: z.number().int(), status: z.string().min(1) }) });
function definiteRefusal(response: ProviderResponse): boolean {
  if (!definiteStatuses.has(response.status) || response.body.byteLength > MaxErrorBodyBytes) return false;
  try { return refusalSchema.parse(JSON.parse(Buffer.from(response.body).toString('utf8'))).error.code === response.status; }
  catch { return false; }
}

type StoreExchange = { response: ProviderResponse } | { error: Failure; notSent: boolean };
async function exchangeStore(client: GeminiClient, send: () => Promise<ProviderResponse>): Promise<StoreExchange> {
  try {
    const response = await send();
    if (response.status >= 200 && response.status < 300 && response.body.byteLength > client.maxResponseBytes)
      return { error: failure('RESPONSE_TOO_LARGE', 'Gemini store response exceeded the configured limit'), notSent: false };
    return { response };
  } catch (error) {
    if (error instanceof GeminiCredentialError) return { error: failure('AUTHENTICATION', 'Gemini credentials are unavailable'), notSent: true };
    if (error instanceof BodyTooLargeError) {
      if (error.status !== undefined && (error.status < 200 || error.status >= 300))
        return { response: { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() } };
      return { error: failure('RESPONSE_TOO_LARGE', 'Gemini store response exceeded the configured limit'), notSent: false };
    }
    return { error: failure('TRANSPORT', 'Gemini store transport failed'), notSent: error instanceof ProviderTransportError && error.isProvablyNotSent };
  }
}

function storeReceipt(client: GeminiClient, call: Call, name: string) {
  return { callId: call.id, provider: 'gemini', providerObjectId: name, observedAt: client.now().toISOString() };
}

/** Delete a named File Search store. A confirmed absence also selects deleted. */
export class DeleteFileSearchStoreOperation implements Mutation<DeleteFileSearchStoreInput, DeleteFileSearchStoreOutput> {
  /** Bind the Gemini client for this mutation. */
  constructor(private readonly client: GeminiClient) {}
  /** Return the manifest operation and its safe repeat policy. */
  definition() { return DeleteFileSearchStoreDefinition; }
  /** The same logical delete retains its Dex Call ID on retries. */
  idempotencyKey(callId: string) { return callId; }
  /** Invoke DELETE once, verifying success and refusal bodies before selecting a branch. */
  async invoke(call: Call, input: DeleteFileSearchStoreInput): Promise<MutationAttempt<DeleteFileSearchStoreOutput>> {
    const empty = { name: '' };
    if (!validName(input.name)) return newMutationBranch('defect', empty, {}, failure('VALIDATION', 'file search store name is invalid'));
    const result = await exchangeStore(this.client, () => this.client.deleteStore(call, input.name, input.force ?? false));
    if ('error' in result) return result.error.kind === 'AUTHENTICATION' ? newMutationBranch('defect', empty, {}, result.error) : newMutationRetry(result.error);
    const { response } = result;
    if (response.status !== 200 && response.status !== 204) {
      if (!definiteRefusal(response)) return newMutationRetry(failure('AVAILABILITY', 'Gemini delete outcome is unconfirmed'));
      if (response.status !== 404) return newMutationBranch('providerRejected', empty, {}, failure('PROVIDER_REJECTION', `Gemini rejected the delete with HTTP ${response.status}`));
    } else if (response.body.length) {
      try {
        const value: unknown = JSON.parse(Buffer.from(response.body).toString('utf8'));
        if (response.status === 204 || !value || typeof value !== 'object' || Array.isArray(value) || 'error' in value) throw new TypeError();
      } catch { return newMutationRetry(failure('PROTOCOL', 'Gemini delete response is invalid')); }
    }
    return newMutationBranch('deleted', { name: input.name }, storeReceipt(this.client, call, input.name));
  }
}

/** Create a File Search store with bounded sends and provider-ID recovery across Execute attempts. */
export class CreateFileSearchStoreOperation implements Mutation<CreateFileSearchStoreInput, FileSearchStore> {
  /** Bind the Gemini client for creation and read-back. */
  constructor(private readonly client: GeminiClient) {}
  /** Return the manifest operation and its bounded repeat policy. */
  definition() { return CreateFileSearchStoreDefinition; }
  /** Identify this creation across Dex retries. */
  idempotencyKey(callId: string) { return callId; }
  /** Dispatch under the SDK Fence and check a previously observed store ID before resending. */
  async invoke(call: Call, input: CreateFileSearchStoreInput): Promise<MutationAttempt<FileSearchStore>> {
    const empty = { name: '' };
    if (!input.displayName || Buffer.byteLength(input.displayName) > 512 || /[\r\n]/.test(input.displayName) || (input.embeddingModel && !input.embeddingModel.startsWith('models/')))
      return newMutationBranch('defect', empty, {}, failure('VALIDATION', 'file search store display name or embedding model is invalid'));
    const cap = definitionMaxSends(this.definition());
    let fence: ReturnType<typeof newFence>;
    try { fence = newFence(call, 30_000, { maxSends: cap }); }
    catch { return newMutationBranch('defect', empty, {}, failure('LOCAL_DEFECT', 'file search store checkpoint could not be initialized')); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return newMutationRetry(failure('TRANSPORT', 'file search store checkpoint is unavailable'));
    const prior = decision.priorSendUpperBound ?? 0;
    const unknown = (error: Failure, exhausted: boolean): MutationAttempt<FileSearchStore> =>
      exhausted ? newMutationUncertain(empty, error, {}) : newMutationRetry(error);
    const storeId = decision.marker?.providerId;
    if (decision.kind !== 'sendAllowed' && storeId && validName(storeId)) {
      const result = await exchangeStore(this.client, () => this.client.readStores(call, '/' + storeId));
      const exhausted = decision.kind === 'readBackRequired';
      if ('error' in result) return unknown(exhausted ? failure('AVAILABILITY', 'Gemini store read-back failed after the send cap') : result.error, exhausted);
      if (result.response.status !== 200) return unknown(failure(result.response.status === 404 ? 'NOT_FOUND' : 'AVAILABILITY', 'Gemini store read-back did not confirm creation'), exhausted);
      try {
        const store = storeSchema.parse(JSON.parse(Buffer.from(result.response.body).toString('utf8')));
        if (store.name !== storeId) throw new TypeError();
        return newMutationBranch('created', store, storeReceipt(this.client, call, store.name));
      } catch { return unknown(failure('PROTOCOL', 'Gemini returned invalid store read-back'), exhausted); }
    }
    if (decision.kind === 'readBackRequired') return newMutationUncertain(empty, failure('AVAILABILITY', 'Gemini create may have succeeded but its identity cannot be confirmed'), {});
    let result: StoreExchange;
    try {
      const body = Buffer.from(JSON.stringify({ displayName: input.displayName, ...(input.embeddingModel ? { embeddingModel: input.embeddingModel } : {}) }));
      result = await fence.dispatch(signal => exchangeStore(this.client, () => this.client.createStore(call, body, signal)));
    } catch { return newMutationRetry(failure('AVAILABILITY', 'Gemini create could not be dispatched safely')); }
    const exhausted = prior + 1 >= (call.maxSendsOverride ?? cap);
    const canResend = async (attempt: MutationAttempt<FileSearchStore>) => {
      try { await fence.recordCanResend(); return attempt; }
      catch { return newMutationRetry<FileSearchStore>(failure('AVAILABILITY', 'Gemini resend checkpoint is unavailable')); }
    };
    if ('error' in result) {
      if (!result.notSent) return unknown(result.error, exhausted);
      return canResend(result.error.kind === 'AUTHENTICATION' && !prior ? newMutationBranch('defect', empty, {}, result.error) : newMutationRetry(result.error));
    }
    const { response } = result;
    if (response.status === 429 || response.status === 503) return canResend(newMutationRetry(failure(response.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Gemini create is temporarily unavailable')));
    if (response.status < 200 || response.status >= 300) {
      if (!prior && definiteRefusal(response)) return canResend(newMutationBranch('providerRejected', empty, {}, failure('PROVIDER_REJECTION', `Gemini rejected the create with HTTP ${response.status}`)));
      return unknown(failure('AVAILABILITY', 'Gemini create outcome is unknown'), exhausted);
    }
    let store: FileSearchStore;
    try { store = storeSchema.parse(JSON.parse(Buffer.from(response.body).toString('utf8'))); }
    catch { return unknown(failure('PROTOCOL', 'Gemini accepted the create but returned invalid store JSON'), exhausted); }
    try { await fence.recordProviderId(store.name); }
    catch { /* The response already confirms creation. */ }
    return newMutationBranch('created', store, storeReceipt(this.client, call, store.name));
  }
}
