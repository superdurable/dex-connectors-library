// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type MutationDefinition, type Mutation, type MutationAttempt, type Query, type QueryAttempt,
} from '@superdurable/connectors-sdk';
import {
  CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence, type Decision, type Fence,
} from '@superdurable/connectors-sdk/singledispatch';
import {
  CopyPathDefinition, DeletePathDefinition, EnsureFolderDefinition, MovePathDefinition, SearchFilesDefinition,
  ContinueFolderDefinition, DownloadFileDefinition, GetMetadataDefinition, ListFolderDefinition, UploadFileDefinition,
} from './generated/definitions.js';
import {
  type DeletedPath, type DeletePathInput, type EnsuredFolder, type EnsureFolderInput,
  type SearchFilesInput, type SearchFilesPage, type TransferPathInput,
  ContinueFolderInputSchema, DownloadFileInputSchema, GetMetadataInputSchema, ListFolderInputSchema,
  UploadFileInputSchema,
  type ContinueFolderInput, type DownloadedFile, type DownloadFileInput, type EntryMetadata,
  type FolderPage, type GetMetadataInput, type ListFolderInput, type UploadedFile, type UploadFileInput,
} from './models.js';
import {
  emptyDownloadedFile, emptyEntryMetadata, emptyFolderPage, emptyUploadedFile,
} from './generated/mock.js';
import type { DropboxClient, DropboxExchange } from './client.js';

function failure(operation: string, kind: Failure['kind'], message: string): Failure {
  return { kind, provider: 'dropbox', operation, message };
}
function queryFailure<T>(operation: string, branch: string, kind: Failure['kind'], message: string, empty: T): QueryAttempt<T> {
  return newQueryBranch(branch, empty, {}, failure(operation, kind, message));
}
function queryRetry<T>(operation: string, kind: Failure['kind'], message: string, delay = 0): QueryAttempt<T> {
  return newQueryRetry(failure(operation, kind, message), delay);
}
function uploadFailure(branch: string, kind: Failure['kind'], message: string): MutationAttempt<UploadedFile> {
  return newMutationBranch(branch, emptyUploadedFile, {}, failure('uploadFile', kind, message));
}
function uploadRetry(kind: Failure['kind'], message: string, delay = 0): MutationAttempt<UploadedFile> {
  return newMutationRetry(failure('uploadFile', kind, message), delay);
}
function validPath(path: string, allowRoot: boolean): boolean {
  if (!path) return allowRoot;
  if (Buffer.byteLength(path, 'utf8') > 4096 || Buffer.from(path, 'utf8').toString('utf8') !== path) return false;
  for (const character of path) if (character.codePointAt(0)! < 32 || character.codePointAt(0) === 127) return false;
  return ['/','id:','ns:','rev:'].some(prefix => path.startsWith(prefix));
}
function requiredString(object: Record<string, unknown>, key: string): string {
  const value = object[key];
  if (value === undefined || value === null) return '';
  if (typeof value !== 'string') throw new TypeError('Dropbox field has an invalid type');
  return value;
}
function objectBody(body: Uint8Array): Record<string, unknown> {
  const value: unknown = JSON.parse(Buffer.from(body).toString('utf8'));
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('Dropbox object is invalid');
  return value as Record<string, unknown>;
}
function decodeEntry(value: unknown, upload = false): EntryMetadata {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('Dropbox entry is invalid');
  const record = value as Record<string, unknown>;
  const kind = upload ? 'file' : requiredString(record, '.tag');
  const entry = { id: requiredString(record, 'id'), name: requiredString(record, 'name'),
    pathDisplay: requiredString(record, 'path_display'), kind };
  if (!['file', 'folder'].includes(kind) || !entry.id || !entry.name || !entry.pathDisplay) throw new TypeError('Dropbox entry identity is incomplete');
  return entry;
}
function decodeFolderPage(body: Uint8Array): FolderPage {
  const record = objectBody(body);
  if (!Array.isArray(record.entries) || typeof record.has_more !== 'boolean') throw new TypeError('Dropbox folder page is invalid');
  const cursor = requiredString(record, 'cursor');
  if (!cursor) throw new TypeError('Dropbox folder cursor is missing');
  return { entries: record.entries.map(item => decodeEntry(item)), cursor, hasMore: record.has_more };
}
function errorSummary(body: Uint8Array): string {
  try { return requiredString(objectBody(body), 'error_summary'); }
  catch { return ''; }
}
function queryDecision<T>(operation: string, exchange: DropboxExchange, empty: T, notFound = '', cursorExpired = ''): QueryAttempt<T> | undefined {
  if (exchange.error === 'credential') return queryFailure(operation, 'defect', 'AUTHENTICATION', 'connection credentials are unavailable or invalid', empty);
  if (exchange.error === 'refresh') return queryRetry(operation, 'AVAILABILITY', 'Dropbox credentials could not be refreshed');
  if (exchange.error === 'request') return queryRetry(operation, 'TRANSPORT', 'Dropbox request failed');
  if (exchange.status === 429) return queryRetry(operation, 'RATE_LIMIT', 'Dropbox rate limited the request', exchange.retryAfterMs);
  if (exchange.status === 408 || exchange.status >= 500) return queryRetry(operation, 'AVAILABILITY', 'Dropbox is temporarily unavailable', exchange.retryAfterMs);
  if (exchange.status === 409) {
    const summary = errorSummary(exchange.body);
    if (notFound && summary.startsWith('path/not_found')) return queryFailure(operation, notFound, 'NOT_FOUND', 'Dropbox did not find the resource', empty);
    if (cursorExpired && summary.startsWith('reset/')) return queryFailure(operation, cursorExpired, 'PROVIDER_REJECTION', 'Dropbox folder cursor expired', empty);
  }
  if (exchange.status !== 200) return queryFailure(operation, 'providerRejected', 'PROVIDER_REJECTION', `Dropbox rejected HTTP ${exchange.status}`, empty);
  if (exchange.error === 'tooLarge') return queryFailure(operation, 'invalidResponse', 'RESPONSE_TOO_LARGE', 'Dropbox response exceeded the configured limit', empty);
  if (exchange.error) return queryRetry(operation, 'TRANSPORT', 'Dropbox response was interrupted');
  return undefined;
}

/** One bounded Dropbox folder-page Query. */
export class ListFolderOperation implements Query<ListFolderInput, FolderPage> {
  /** Bind the provider client. */ constructor(private readonly client: DropboxClient) { if (!client) throw new TypeError('Dropbox client is required'); }
  /** Return stable manifest metadata. */ definition() { return ListFolderDefinition; }
  /** List one folder page. */
  async invoke(call: Call, input: ListFolderInput): Promise<QueryAttempt<FolderPage>> {
    input = ListFolderInputSchema.parse(input);
    const path = input.path ?? '';
    if (!validPath(path, true) || !Number.isInteger(input.limit) || input.limit < 1 || input.limit > 2000)
      return queryFailure('listFolder', 'defect', 'VALIDATION', 'folder path or page limit is invalid', emptyFolderPage);
    const exchange = await this.client.postJSON(call, '/2/files/list_folder', { path, limit: input.limit });
    const decision = queryDecision('listFolder', exchange, emptyFolderPage, 'notFound');
    if (decision) return decision;
    try { return newQueryBranch('listed', decodeFolderPage(exchange.body)); }
    catch { return queryFailure('listFolder', 'invalidResponse', 'PROTOCOL', 'Dropbox returned invalid JSON', emptyFolderPage); }
  }
}

/** One Dropbox entry-metadata Query. */
export class GetMetadataOperation implements Query<GetMetadataInput, EntryMetadata> {
  /** Bind the provider client. */ constructor(private readonly client: DropboxClient) { if (!client) throw new TypeError('Dropbox client is required'); }
  /** Return stable manifest metadata. */ definition() { return GetMetadataDefinition; }
  /** Read one file or folder identity. */
  async invoke(call: Call, input: GetMetadataInput): Promise<QueryAttempt<EntryMetadata>> {
    input = GetMetadataInputSchema.parse(input);
    if (!validPath(input.path, false)) return queryFailure('getMetadata', 'defect', 'VALIDATION', 'file or folder path is invalid', emptyEntryMetadata);
    const exchange = await this.client.postJSON(call, '/2/files/get_metadata', { path: input.path });
    const decision = queryDecision('getMetadata', exchange, emptyEntryMetadata, 'notFound');
    if (decision) return decision;
    try { return newQueryBranch('found', decodeEntry(objectBody(exchange.body))); }
    catch { return queryFailure('getMetadata', 'invalidResponse', 'PROTOCOL', 'Dropbox returned invalid JSON', emptyEntryMetadata); }
  }
}

/** One Dropbox cursor-continuation Query. */
export class ContinueFolderOperation implements Query<ContinueFolderInput, FolderPage> {
  /** Bind the provider client. */ constructor(private readonly client: DropboxClient) { if (!client) throw new TypeError('Dropbox client is required'); }
  /** Return stable manifest metadata. */ definition() { return ContinueFolderDefinition; }
  /** Read the next folder page or change set. */
  async invoke(call: Call, input: ContinueFolderInput): Promise<QueryAttempt<FolderPage>> {
    input = ContinueFolderInputSchema.parse(input);
    const cursor = input.cursor;
    if (!cursor || Buffer.byteLength(cursor) > 4096 || Buffer.from(cursor).toString('utf8') !== cursor || /[\r\n]/.test(cursor) || cursor.includes('\0'))
      return queryFailure('continueFolder', 'defect', 'VALIDATION', 'folder cursor is invalid', emptyFolderPage);
    const exchange = await this.client.postJSON(call, '/2/files/list_folder/continue', { cursor });
    const decision = queryDecision('continueFolder', exchange, emptyFolderPage, '', 'cursorExpired');
    if (decision) return decision;
    try { return newQueryBranch('listed', decodeFolderPage(exchange.body)); }
    catch { return queryFailure('continueFolder', 'invalidResponse', 'PROTOCOL', 'Dropbox returned invalid JSON', emptyFolderPage); }
  }
}

/** One bounded Dropbox content Query. */
export class DownloadFileOperation implements Query<DownloadFileInput, DownloadedFile> {
  /** Bind the provider client. */ constructor(private readonly client: DropboxClient) { if (!client) throw new TypeError('Dropbox client is required'); }
  /** Return stable manifest metadata. */ definition() { return DownloadFileDefinition; }
  /** Return one file identity and Base64 content. */
  async invoke(call: Call, input: DownloadFileInput): Promise<QueryAttempt<DownloadedFile>> {
    input = DownloadFileInputSchema.parse(input);
    if (!validPath(input.path, false)) return queryFailure('downloadFile', 'defect', 'VALIDATION', 'file path is invalid', emptyDownloadedFile);
    const exchange = await this.client.download(call, input.path);
    if (exchange.error === 'credential') return queryFailure('downloadFile', 'defect', 'AUTHENTICATION', 'connection credentials are unavailable or invalid', emptyDownloadedFile);
    if (exchange.error === 'refresh') return queryRetry('downloadFile', 'AVAILABILITY', 'Dropbox credentials could not be refreshed');
    if (exchange.error === 'request') return queryRetry('downloadFile', 'TRANSPORT', 'Dropbox download request failed');
    if (exchange.status === 429) return queryRetry('downloadFile', 'RATE_LIMIT', 'Dropbox rate limited the download', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return queryRetry('downloadFile', 'AVAILABILITY', 'Dropbox download is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status === 409 && errorSummary(exchange.body).startsWith('path/not_found'))
      return queryFailure('downloadFile', 'notFound', 'NOT_FOUND', 'Dropbox did not find the file', emptyDownloadedFile);
    if (exchange.status !== 200) return queryFailure('downloadFile', 'providerRejected', 'PROVIDER_REJECTION', `Dropbox rejected HTTP ${exchange.status}`, emptyDownloadedFile);
    if (exchange.error === 'tooLarge') return queryFailure('downloadFile', 'tooLarge', 'RESPONSE_TOO_LARGE', 'Dropbox file exceeds the configured download limit', emptyDownloadedFile);
    if (exchange.error) return queryRetry('downloadFile', 'TRANSPORT', 'Dropbox download response was interrupted');
    try {
      const file = decodeEntry(JSON.parse(exchange.metadata));
      if (file.kind !== 'file') throw new TypeError('Dropbox metadata is not a file');
      return newQueryBranch('downloaded', { file, contentBase64: Buffer.from(exchange.body).toString('base64'), contentBytes: exchange.body.length });
    } catch { return queryFailure('downloadFile', 'invalidResponse', 'PROTOCOL', 'Dropbox returned invalid file metadata', emptyDownloadedFile); }
  }
}

/** One bounded Dropbox replacement Mutation. */
export class UploadFileOperation implements Mutation<UploadFileInput, UploadedFile> {
  /** Bind the provider client. */ constructor(private readonly client: DropboxClient) { if (!client) throw new TypeError('Dropbox client is required'); }
  /** Return stable manifest metadata. */ definition() { return UploadFileDefinition; }
  /** Record stable call identity; Dropbox uses absolute overwrite rather than a request key. */ idempotencyKey(callID: string, input: UploadFileInput): string { void input; return callID; }
  /** Overwrite the same path with the same bytes on every retry. */
  async invoke(call: Call, input: UploadFileInput): Promise<MutationAttempt<UploadedFile>> {
    input = UploadFileInputSchema.parse(input);
    if (!input.path.startsWith('/') || !validPath(input.path, false)) return uploadFailure('defect', 'VALIDATION', 'upload path must be absolute');
    if (Math.floor(input.contentBase64.length / 4) * 3 > this.client.maxUploadBytes) return uploadFailure('defect', 'VALIDATION', 'upload exceeds the configured byte limit');
    const content = Buffer.from(input.contentBase64, 'base64');
    if (content.toString('base64') !== input.contentBase64) return uploadFailure('defect', 'VALIDATION', 'upload content must be bounded Base64');
    if (content.length > this.client.maxUploadBytes) return uploadFailure('defect', 'VALIDATION', 'upload content must be bounded Base64');
    const exchange = await this.client.upload(call, input.path, content);
    if (exchange.error === 'credential' && exchange.status === 0) {
      // An earlier attempt may have stored the file, so defect would misreport it.
      if ((call.context?.attempt ?? 1) > 1) return uploadRetry('AUTHENTICATION', 'connection credentials are unavailable or invalid after a possible earlier upload');
      return uploadFailure('defect', 'AUTHENTICATION', 'connection credentials are unavailable or invalid');
    }
    if (exchange.error === 'credential') return uploadRetry('PROTOCOL', 'Dropbox echoed the access token, so the overwrite is repeated', exchange.retryAfterMs);
    if (exchange.error === 'refresh') return uploadRetry('AVAILABILITY', 'Dropbox credentials could not be refreshed');
    if (exchange.error === 'request') return uploadRetry('TRANSPORT', 'Dropbox upload request failed');
    if (exchange.status === 429) return uploadRetry('RATE_LIMIT', 'Dropbox rate limited the upload', exchange.retryAfterMs);
    if (exchange.status === 408 || exchange.status >= 500) return uploadRetry('AVAILABILITY', 'Dropbox upload is temporarily unavailable', exchange.retryAfterMs);
    if (exchange.status !== 200 && isDefiniteUploadRefusal(exchange)) return uploadFailure('providerRejected', 'PROVIDER_REJECTION', `Dropbox rejected HTTP ${exchange.status}`);
    if (exchange.status !== 200) return uploadRetry('PROTOCOL', `Dropbox answered the overwrite with unsettled HTTP ${exchange.status}`, exchange.retryAfterMs);
    // The overwrite is absolute, so an unusable 2xx body repeats it instead of selecting invalidResponse.
    if (exchange.error === 'tooLarge') return uploadRetry('RESPONSE_TOO_LARGE', 'Dropbox upload metadata exceeded the configured limit');
    if (exchange.error) return uploadRetry('TRANSPORT', 'Dropbox upload response was interrupted');
    try { return newMutationBranch('uploaded', { file: decodeEntry(objectBody(exchange.body), true) }); }
    catch { return uploadRetry('PROTOCOL', 'Dropbox returned invalid upload metadata'); }
  }
}

const definiteRefusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

/** An allowlisted status or Dropbox's documented 409 error, when the fully read body describes no stored file. */
function isDefiniteUploadRefusal(exchange: DropboxExchange): boolean {
  if (exchange.error) return false;
  let wire: unknown;
  try { wire = JSON.parse(Buffer.from(exchange.body).toString('utf8')); } catch { wire = undefined; }
  const fields = wire && typeof wire === 'object' && !Array.isArray(wire) ? wire as { id?: unknown; error_summary?: unknown } : undefined;
  if (fields && fields.id !== undefined && fields.id !== null && fields.id !== '') return false;
  if (definiteRefusalStatuses.has(exchange.status)) return true;
  return exchange.status === 409 && typeof fields?.error_summary === 'string' && fields.error_summary !== '';
}

/** Read a bounded page of matches for one file or folder name fragment. */
export class SearchFilesOperation implements Query<SearchFilesInput, SearchFilesPage> {
  /** Bind the Dropbox client. */ constructor(private readonly client: DropboxClient) { if (!client) throw new TypeError('Dropbox client is required'); }
  /** Return the generated search contract. */ definition() { return SearchFilesDefinition; }
  /** Search once with a validated path and page size. */
  async invoke(call: Call, input: SearchFilesInput): Promise<QueryAttempt<SearchFilesPage>> {
    const operation = 'searchFiles';
    const zero = { entries: [], hasMore: false };
    const { query, path = '', maxResults = 0 } = input;
    if (!query || /^\p{White_Space}|\p{White_Space}$/u.test(query) || Buffer.byteLength(query) > 1000 ||
        Buffer.from(query).toString('utf8') !== query || !validPath(path, true) ||
        !Number.isInteger(maxResults) || maxResults < 0 || maxResults > 1000)
      return queryFailure(operation, 'defect', 'VALIDATION', 'search query, path, or page size is invalid', zero);
    const options = { max_results: maxResults || 20, ...(path && { path }) };
    const exchange = await this.client.postJSON(call, '/2/files/search_v2', { query, options });
    const failed = queryDecision<SearchFilesPage>(operation, exchange, zero);
    if (failed) return failed;
    try { return newQueryBranch('found', decodeSearchPage(exchange.body)); }
    catch { return queryFailure(operation, 'invalidResponse', 'PROTOCOL', 'Dropbox returned invalid JSON', zero); }
  }
}

/** Create one absolute folder path if it is absent. */
export class EnsureFolderOperation implements Mutation<EnsureFolderInput, EnsuredFolder> {
  /** Bind the Dropbox client. */ constructor(private readonly client: DropboxClient) { if (!client) throw new TypeError('Dropbox client is required'); }
  /** Return the generated folder contract. */ definition() { return EnsureFolderDefinition; }
  /** Use the stable call ID for the receipt. */ idempotencyKey(callId: string): string { return callId; }
  /** Ensure the folder without autorenaming. */
  async invoke(call: Call, input: EnsureFolderInput): Promise<MutationAttempt<EnsuredFolder>> {
    const operation = 'ensureFolder';
    const { path } = input;
    if (!absolutePath(path))
      return fileBranch(operation, 'defect', { path: '' }, 'VALIDATION', 'folder path must be absolute');
    const exchange = await this.client.postJSON(call, '/2/files/create_folder_v2', { path, autorename: false });
    return classifyFileWrite(operation, exchange, { path }, 'ensured', 'path/conflict/folder', 'folder');
  }
}

/** Delete one file or folder, accepting a provider-confirmed absence. */
export class DeletePathOperation implements Mutation<DeletePathInput, DeletedPath> {
  /** Bind the Dropbox client. */ constructor(private readonly client: DropboxClient) { if (!client) throw new TypeError('Dropbox client is required'); }
  /** Return the generated deletion contract. */ definition() { return DeletePathDefinition; }
  /** Use the stable call ID for the receipt. */ idempotencyKey(callId: string): string { return callId; }
  /** Delete the selected path or ID. */
  async invoke(call: Call, input: DeletePathInput): Promise<MutationAttempt<DeletedPath>> {
    const operation = 'deletePath';
    const { path } = input;
    if (!validPath(path, false) || path.startsWith('rev:'))
      return fileBranch(operation, 'defect', { path: '' }, 'VALIDATION', 'delete path is invalid');
    const exchange = await this.client.postJSON(call, '/2/files/delete_v2', { path });
    return classifyFileWrite(operation, exchange, { path }, 'deleted', 'path_lookup/not_found');
  }
}

/** Copy to a fixed destination, checking it before a permitted resend. */
export class CopyPathOperation implements Mutation<TransferPathInput, EntryMetadata> {
  /** Bind the Dropbox client. */ constructor(private readonly client: DropboxClient) { if (!client) throw new TypeError('Dropbox client is required'); }
  /** Return the generated copy contract. */ definition() { return CopyPathDefinition; }
  /** Use the stable call ID for dispatch and receipts. */ idempotencyKey(callId: string): string { return callId; }
  /** Copy without autorenaming the destination. */
  invoke(call: Call, input: TransferPathInput): Promise<MutationAttempt<EntryMetadata>> {
    return transferPath(this.client, call, input, this.definition(), '/2/files/copy_v2', 'copied');
  }
}

/** Move to a fixed destination, checking it before a permitted resend. */
export class MovePathOperation implements Mutation<TransferPathInput, EntryMetadata> {
  /** Bind the Dropbox client. */ constructor(private readonly client: DropboxClient) { if (!client) throw new TypeError('Dropbox client is required'); }
  /** Return the generated move contract. */ definition() { return MovePathDefinition; }
  /** Use the stable call ID for dispatch and receipts. */ idempotencyKey(callId: string): string { return callId; }
  /** Move or rename without autorenaming the destination. */
  invoke(call: Call, input: TransferPathInput): Promise<MutationAttempt<EntryMetadata>> {
    return transferPath(this.client, call, input, this.definition(), '/2/files/move_v2', 'moved');
  }
}

function decodeSearchPage(body: Uint8Array): SearchFilesPage {
  const answer = objectBody(body);
  const cursor = requiredString(answer, 'cursor');
  if (!Array.isArray(answer.matches) || typeof answer.has_more !== 'boolean' || answer.has_more && !cursor)
    throw new TypeError('Dropbox search page is incomplete');
  const entries = answer.matches.map(match => decodeEntry(match?.metadata?.metadata));
  return { entries, hasMore: answer.has_more, ...(cursor && { cursor }) };
}

function absolutePath(path: string): boolean {
  return path.startsWith('/') && !path.endsWith('/') && validPath(path, false);
}

function fileBranch<Output>(operation: string, branch: string, empty: Output, kind: Failure['kind'], message: string): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, {}, failure(operation, kind, message));
}

function fileRetry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, kind, message), delay);
}

function definiteWriteRefusal(exchange: DropboxExchange): boolean {
  let summary: string;
  try {
    const answer = objectBody(exchange.body);
    if ('metadata' in answer) return false;
    summary = requiredString(answer, 'error_summary');
  } catch { return false; }
  if (exchange.status === 409) return summary.startsWith('to/conflict/file/');
  return !!summary && [400, 401, 403, 404, 411, 413, 414, 415, 422].includes(exchange.status);
}

function classifyFileWrite(
  operation: string, exchange: DropboxExchange, value: { path: string }, success: string,
  acceptedConflict: string, requiredKind = '',
): MutationAttempt<{ path: string }> {
  const { status, error, retryAfterMs } = exchange;
  const zero = { path: '' };
  if (error === 'credential')
    return fileBranch(operation, 'defect', zero, 'AUTHENTICATION', 'connection credentials are unavailable or invalid');
  if (error === 'refresh') return fileRetry(operation, 'AVAILABILITY', 'Dropbox credentials could not be refreshed');
  if (error === 'request') return fileRetry(operation, 'TRANSPORT', 'Dropbox request failed');
  if (status === 429) return fileRetry(operation, 'RATE_LIMIT', 'Dropbox rate limited the request', retryAfterMs);
  if (status === 408 || status >= 500) return fileRetry(operation, 'AVAILABILITY', 'Dropbox is temporarily unavailable', retryAfterMs);
  if (status === 409 && errorSummary(exchange.body).startsWith(acceptedConflict)) return newMutationBranch(success, value);
  if (status !== 200) return !error && definiteWriteRefusal(exchange) ?
    fileBranch(operation, 'providerRejected', zero, 'PROVIDER_REJECTION', `Dropbox rejected HTTP ${status}`) :
    fileRetry(operation, 'AVAILABILITY', 'Dropbox write outcome is unknown', retryAfterMs);
  if (error === 'tooLarge') return fileRetry(operation, 'RESPONSE_TOO_LARGE', 'Dropbox response exceeded the configured limit', retryAfterMs);
  if (error) return fileRetry(operation, 'TRANSPORT', 'Dropbox response was interrupted');
  try {
    const entry = decodeEntry(objectBody(exchange.body).metadata);
    if (requiredKind && entry.kind !== requiredKind) throw new TypeError('unexpected Dropbox entry kind');
    return newMutationBranch(success, value);
  } catch {
    return fileRetry(operation, 'PROTOCOL', 'Dropbox returned invalid JSON', retryAfterMs);
  }
}

function samePath(left: string, right: string): boolean {
  const literal = left.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  return new RegExp('^' + literal + '(?![\\s\\S])', 'iu').test(right);
}

async function transferPath(
  client: DropboxClient, call: Call, input: TransferPathInput, definition: MutationDefinition, endpoint: string, success: string,
): Promise<MutationAttempt<EntryMetadata>> {
  const operation = definition.operation.operationId;
  const { fromPath, toPath } = input;
  if (!validPath(fromPath, false) || fromPath.startsWith('rev:') || !absolutePath(toPath) || samePath(fromPath, toPath))
    return fileBranch(operation, 'defect', emptyEntryMetadata, 'VALIDATION', 'source or destination path is invalid');

  const maxSends = call.maxSendsOverride ?? definitionMaxSends(definition);
  let fence: Fence;
  try { fence = newFence(call, definition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
  catch { return fileBranch(operation, 'defect', emptyEntryMetadata, 'LOCAL_DEFECT', 'transfer dispatch fence is unavailable'); }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return fileRetry(operation, 'AVAILABILITY', 'transfer checkpoint cannot be trusted');
  const prior = decision.priorSendUpperBound ?? 0;
  if (prior || decision.kind !== 'sendAllowed') {
    const read = await client.postJSON(call, '/2/files/get_metadata', { path: toPath });
    const outcome = transferReadBack(operation, success, read, decision);
    if (outcome) return outcome;
  }

  const send = client.postJSON.bind(client, call, endpoint, { from_path: fromPath, to_path: toPath, autorename: false });
  let exchange: DropboxExchange;
  try { exchange = await fence.dispatch(send); }
  catch (error) {
    if (error instanceof CheckpointError || error instanceof InsufficientTimeError || error instanceof DispatchNotAllowedError ||
        error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError))
      return fileRetry(operation, 'AVAILABILITY', 'transfer was not dispatched');
    throw error;
  }
  return classifyTransfer(fence, operation, success, toPath, exchange, prior, maxSends);
}

function transferReadBack(operation: string, success: string, response: DropboxExchange, decision: Decision): MutationAttempt<EntryMetadata> | undefined {
  const requiresConfirmation = decision.kind === 'readBackRequired';
  if (!response.error && response.status === 200) {
    try {
      const entry = decodeEntry(objectBody(response.body));
      if (decision.marker?.providerId === entry.id) return newMutationBranch(success, entry);
      if (requiresConfirmation) return transferUncertain(operation, 'destination exists but cannot be attributed to this call');
      return undefined;
    } catch {
      return fileRetry(operation, 'AVAILABILITY', 'destination read-back is unavailable', response.retryAfterMs);
    }
  }
  if (!response.error && response.status === 409 && errorSummary(response.body).startsWith('path/not_found'))
    return requiresConfirmation ? transferUncertain(operation, 'send cap reached and destination is absent') : undefined;
  return fileRetry(operation, 'AVAILABILITY', 'destination read-back is unavailable', response.retryAfterMs);
}

async function classifyTransfer(
  fence: Fence, operation: string, success: string, destination: string, exchange: DropboxExchange, prior: number, maxSends: number,
): Promise<MutationAttempt<EntryMetadata>> {
  const { error, status, retryAfterMs } = exchange;
  if (error === 'credential') {
    if (prior) return fileRetry(operation, 'AVAILABILITY', 'earlier transfer may have succeeded');
    await recordResend(fence);
    return fileBranch(operation, 'defect', emptyEntryMetadata, 'AUTHENTICATION', 'connection credentials are unavailable or invalid');
  }
  if (error === 'refresh') {
    await recordResend(fence);
    return fileRetry(operation, 'AVAILABILITY', 'Dropbox credentials could not be refreshed');
  }
  if (error === 'request') return fileRetry(operation, 'TRANSPORT', 'Dropbox transfer request failed');
  if (status === 429 || status === 503) {
    if (!await recordResend(fence)) return fileRetry(operation, 'AVAILABILITY', 'transfer retry checkpoint is unavailable');
    return fileRetry(operation, status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Dropbox did not process the transfer', retryAfterMs);
  }
  if (status === 408 || status >= 500)
    return fileRetry(operation, 'AVAILABILITY', 'Dropbox transfer outcome is unknown', retryAfterMs);
  if (status !== 200) {
    if (error || prior || !definiteWriteRefusal(exchange)) {
      return prior + 1 >= maxSends ? transferUncertain(operation, 'transfer outcome cannot be confirmed') :
        fileRetry(operation, 'AVAILABILITY', 'transfer outcome is unknown', retryAfterMs);
    }
    if (!await recordResend(fence)) return fileRetry(operation, 'AVAILABILITY', 'refusal checkpoint unavailable');
    return fileBranch(operation, 'providerRejected', emptyEntryMetadata, 'PROVIDER_REJECTION', `Dropbox rejected transfer with HTTP ${status}`);
  }
  if (error) return fileRetry(operation, 'TRANSPORT', 'Dropbox transfer response was interrupted');
  let entry: EntryMetadata;
  try {
    entry = decodeEntry(objectBody(exchange.body).metadata);
    if (!samePath(entry.pathDisplay, destination)) throw new TypeError('unexpected destination');
  } catch {
    return fileRetry(operation, 'PROTOCOL', 'Dropbox transfer identity was invalid');
  }
  try { await fence.recordProviderId(entry.id); }
  catch (checkpointError) {
    // The durable claim still counts this send.
    if (!(checkpointError instanceof CheckpointError)) throw checkpointError;
  }
  return newMutationBranch(success, entry);
}

async function recordResend(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); }
  catch (error) {
    if (error instanceof CheckpointError) return false;
    throw error;
  }
  return true;
}

function transferUncertain(operation: string, message: string): MutationAttempt<EntryMetadata> {
  return newMutationUncertain(emptyEntryMetadata, failure(operation, 'AVAILABILITY', message));
}
