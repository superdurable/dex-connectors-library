// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, newQueryRetry, type Call, type Failure, type Query, type QueryAttempt } from '@superdurable/connectors-sdk';
import { BodyTooLargeError, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { z } from 'zod';
import { GeminiClient, GeminiCredentialError } from './client.js';
import { GetFileSearchStoreDefinition, ListFileSearchStoresDefinition } from './generated/definitions.js';
import type { GetFileSearchStoreInput, ListFileSearchStoresInput, FileSearchStore, FileSearchStoresPage } from './generated/models.js';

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
