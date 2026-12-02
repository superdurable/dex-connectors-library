// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash } from 'node:crypto';
import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type CallID, type Failure, type IdempotencyKey, type Mutation, type MutationAttempt,
  type MutationDefinition, type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { CheckpointError, DispatchNotAllowedError, Fence, InsufficientTimeError } from '@superdurable/connectors-sdk/singledispatch';
import type { BoxClient, BoxExchange } from './client.js';
import * as contracts from './generated/definitions.js';
import * as models from './generated/models.js';

type Kind = Failure['kind'];
type Document = Record<string, unknown>;
type ItemType = 'folder' | 'file';
type Destination = 'absent' | 'matched' | 'conflicted' | 'unavailable';
type Decode<Output> = (raw: unknown) => Output;

const itemIDPattern = /^[0-9]{1,40}(?![\s\S])/;
const accessLevels = new Set(['open', 'company', 'collaborators']);
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

interface Problem {
  kind: Kind;
  message: string;
  branch?: string;
  delay?: number;
}

abstract class Operation<Input, Output> {
  protected abstract readonly operation: string;

  /** Bind an authenticated Box client. */
  constructor(protected readonly client: BoxClient) {}
  abstract invoke(call: Call, input: Input): Promise<QueryAttempt<Output> | MutationAttempt<Output>>;

  protected failure(problem: Problem): Failure {
    return { kind: problem.kind, provider: 'box', operation: this.operation, message: problem.message };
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

  protected async read(call: Call, path: string, empty: Output, branch: string, decode: Decode<Output>,
    hasNotFound = true): Promise<QueryAttempt<Output>> {
    const exchange = await this.client.itemRequest(call, 'GET', path);
    let problem = commonProblem(exchange, false);
    if (!problem && exchange.status !== 200)
      problem = exchange.status === 404 && hasNotFound ? notFound() : rejected(exchange.status);
    if (!problem) {
      if (exchange.error === 'tooLarge')
        problem = { branch: 'invalidResponse', kind: 'RESPONSE_TOO_LARGE', message: 'Box response exceeded the configured limit' };
      else if (exchange.error) problem = { kind: 'TRANSPORT', message: 'Box response was interrupted' };
      else {
        try { return newQueryBranch(branch, decode(decodeResponse(exchange.body))); }
        catch { problem = { branch: 'invalidResponse', kind: 'PROTOCOL', message: 'Box response is incomplete or malformed' }; }
      }
    }
    return problem.branch ? newQueryBranch(problem.branch, empty, {}, this.failure(problem))
      : newQueryRetry(this.failure(problem), problem.delay);
  }
}

interface Write<Output> {
  method: 'PUT' | 'DELETE';
  path: string;
  empty: Output;
  branch: string;
  decode: Decode<Output>;
  payload?: Document;
}

interface Creation<Output> {
  path: string;
  name: string;
  parentId: string;
  branch: string;
  empty: Output;
  decode: Decode<Output>;
  itemType: ItemType;
  file?: { content: Uint8Array; digest: string };
}

abstract class WriteOperation<Input, Output> extends Operation<Input, Output> implements Mutation<Input, Output> {
  protected abstract readonly contract: MutationDefinition;
  abstract override invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;

  /** Return the manifest-generated Mutation definition. */
  definition(): MutationDefinition { return this.contract; }

  /** Correlate attempts with the original Dex call. */
  idempotencyKey(callID: CallID): IdempotencyKey { return callID; }

  protected outcome(empty: Output, problem: Problem): MutationAttempt<Output> {
    if (problem.branch === 'uncertain') return newMutationUncertain(empty, this.failure(problem));
    if (problem.branch) return newMutationBranch(problem.branch, empty, {}, this.failure(problem));
    return newMutationRetry(this.failure(problem), problem.delay);
  }

  protected defect(empty: Output, message: string): MutationAttempt<Output> {
    return this.outcome(empty, { branch: 'defect', kind: 'VALIDATION', message });
  }

  protected async write(call: Call, request: Write<Output>): Promise<MutationAttempt<Output>> {
    const exchange = await this.client.itemRequest(call, request.method, request.path, request.payload);
    const isDelete = request.method === 'DELETE';
    let problem = commonProblem(exchange, true);
    if (!problem && exchange.status !== (isDelete ? 204 : 200)) {
      if (definiteRefusal(exchange)) problem = exchange.status === 404 ? notFound() : rejected(exchange.status);
      else problem = { kind: 'AVAILABILITY', message: 'Box write outcome is unknown' };
    }
    if (!problem) {
      if (isDelete && (exchange.body.length || exchange.error === 'tooLarge'))
        problem = { kind: 'PROTOCOL', message: 'Box returned unexpected deletion content' };
      else if (exchange.error === 'tooLarge')
        problem = { kind: 'RESPONSE_TOO_LARGE', message: 'Box response exceeded the configured limit' };
      else if (exchange.error) problem = { kind: 'TRANSPORT', message: 'Box response was interrupted' };
      else {
        try { return newMutationBranch(request.branch, request.decode(isDelete ? undefined : decodeResponse(exchange.body))); }
        catch { problem = { kind: 'PROTOCOL', message: 'Box response is incomplete or malformed' }; }
      }
    }
    return this.outcome(request.empty, problem);
  }

  protected async create(call: Call, request: Creation<Output>): Promise<MutationAttempt<Output>> {
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = new Fence(call, this.contract.stepDefaults.executeMethodTimeoutMs!, { maxSends }); }
    catch { return this.outcome(request.empty, { branch: 'defect', kind: 'LOCAL_DEFECT', message: 'dispatch fence is unavailable' }); }
    const decision = fence.decide();
    const unavailable = { kind: 'AVAILABILITY', message: 'Box creation checkpoint is unavailable' } as const;
    if (decision.kind === 'failClosed') return this.outcome(request.empty, unavailable);
    if (decision.kind === 'readBackRequired' || decision.kind === 'readBackThenResendAllowed') {
      const destination = await this.readDestination(call, request);
      if (destination === 'unavailable')
        return this.outcome(request.empty, { kind: 'AVAILABILITY', message: 'Box destination read-back is unavailable' });
      if (decision.kind === 'readBackRequired') {
        const message = {
          matched: 'matching destination does not identify this Box write',
          conflicted: 'destination name conflicts with a possible Box write',
          absent: 'send cap reached without confirming the Box write',
        }[destination];
        return this.uncertain(request.empty, message);
      }
    }

    const priorSends = decision.priorSendUpperBound ?? 0;
    const canResend = priorSends + 1 < maxSends;
    const payload = { name: request.name, parent: { id: request.parentId } };
    const file = request.file ? { name: request.name, content: request.file.content } : undefined;
    const send = await this.client.prepareItemRequest(call, 'POST', request.path, payload, file);
    if (typeof send !== 'function') {
      if (priorSends) return this.outcome(request.empty, { kind: 'AVAILABILITY', message: 'connection unavailable after a possible create' });
      try { await fence.recordNotSent(); } catch { return this.outcome(request.empty, unavailable); }
      return this.outcome(request.empty, send.error === 'credential'
        ? { branch: 'defect', kind: 'AUTHENTICATION', message: 'Box credentials are unavailable or invalid' }
        : { kind: 'AVAILABILITY', message: 'credential refresh unavailable' });
    }

    let exchange: BoxExchange;
    try { exchange = await fence.dispatch(send); }
    catch (error) {
      if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError)
        return this.outcome(request.empty, unavailable);
      return this.unknownCreate(call, request, canResend);
    }
    if (exchange.status === 429 || exchange.status === 503) {
      if (!await recordRefusal(fence)) return this.outcome(request.empty, unavailable);
      return this.outcome(request.empty, { kind: exchange.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY',
        message: 'Box did not process the create', delay: exchange.retryAfterMs });
    }
    if (exchange.error || exchange.status === 408 || exchange.status >= 500)
      return this.unknownCreate(call, request, canResend, exchange.retryAfterMs);
    if (exchange.status !== 200 && exchange.status !== 201) {
      if (!priorSends && definiteRefusal(exchange)) {
        if (!await recordRefusal(fence)) return this.outcome(request.empty, unavailable);
        return this.outcome(request.empty, rejected(exchange.status));
      }
      return this.unknownCreate(call, request, canResend);
    }
    try { return newMutationBranch(request.branch, request.decode(decodeResponse(exchange.body))); }
    catch { return this.unknownCreate(call, request, canResend); }
  }

  private uncertain(empty: Output, message: string): MutationAttempt<Output> {
    return this.outcome(empty, { branch: 'uncertain', kind: 'TRANSPORT', message });
  }

  private async unknownCreate(call: Call, request: Creation<Output>, canResend: boolean, delay = 0): Promise<MutationAttempt<Output>> {
    if (canResend || await this.readDestination(call, request) === 'unavailable')
      return this.outcome(request.empty, { kind: 'AVAILABILITY', message: 'Box create outcome is unknown', delay });
    return this.uncertain(request.empty, 'send cap reached without a request-unique confirmation');
  }

  private async readDestination(call: Call, request: Creation<Output>): Promise<Destination> {
    const fields = request.file ? 'id,type,name,sha1,size' : 'id,type,name';
    for (let offset = 0; offset <= 10_000; offset += 1000) {
      const path = `/2.0/folders/${request.parentId}/items?fields=${fields}&limit=1000&offset=${offset}`;
      const exchange = await this.client.itemRequest(call, 'GET', path);
      if (exchange.error || exchange.status !== 200) return 'unavailable';
      let count: number;
      let total: bigint;
      try {
        const raw = decodeResponse(exchange.body);
        if (request.file) {
          const document = object(raw);
          const files = entries(document).map(fileFields);
          count = files.length;
          total = integerValue(integer(document, 'total_count'));
          if (total < 0n) return 'unavailable';
          const match = files.find(file => file.name === request.name);
          if (match) return validID(match.id) && match.type === 'file' &&
            match.sha1.toUpperCase() === request.file.digest && integerValue(match.size) === BigInt(request.file.content.length)
            ? 'matched' : 'conflicted';
        } else {
          const page = itemPage(raw);
          const match = page.entries.find(item => item.name === request.name);
          if (match) return match.type === request.itemType ? 'matched' : 'conflicted';
          count = page.entries.length;
          total = integerValue(page.total_count);
        }
      } catch { return 'unavailable'; }
      if (BigInt(offset + count) >= total) return 'absent';
      if (!count) return 'unavailable';
    }
    return 'unavailable';
  }
}

abstract class ChangeItem<Input> extends WriteOperation<Input, models.UpdatedBoxItem> {
  protected async update(call: Call, itemType: ItemType, id: string, branch: string, name: string, parent: string,
    access: string): Promise<MutationAttempt<models.UpdatedBoxItem>> {
    const payload: Document = {};
    if (name) payload.name = name;
    if (parent) payload.parent = { id: parent };
    if (access) payload.shared_link = { access };
    const path = `/2.0/${itemType}s/${id}?fields=id,type,name,parent,shared_link`;
    return this.write(call, { method: 'PUT', path, empty: emptyUpdatedItem, branch, payload, decode: raw => {
      const value = object(raw);
      const item = identity(value);
      const parentId = text(nested(value, 'parent'), 'id');
      const link = nested(value, 'shared_link');
      const linkURL = text(link, 'url'), linkAccess = text(link, 'access');
      if (item.id !== id || item.type !== itemType || !item.name || (name && item.name !== name) ||
        (parent && parentId !== parent) || (access && (!linkURL || linkAccess !== access)))
        throw new TypeError('Box update response differs from request');
      return { ...item, ...(parentId ? { parentId } : {}) };
    } });
  }
}

const emptyItem: models.CreatedBoxItem = { id: '', type: '', name: '', parentId: '' };
const emptyCreatedFile: models.CreatedBoxFile = { fileId: '', name: '', sha1: '', parentId: '' };
const emptyUpdatedItem: models.UpdatedBoxItem = { id: '', type: '', name: '' };
const emptyPage: models.BoxItemPage = { entries: [], limit: 0, offset: 0, total_count: 0 };

/** Create one named Box folder under a parent folder. */
export class CreateFolderOperation extends WriteOperation<models.CreateBoxFolderInput, models.CreatedBoxItem> {
  protected readonly operation = 'createFolder';
  protected readonly contract = contracts.CreateFolderDefinition;

  /** Create one named Box folder under a parent folder. */
  override async invoke(call: Call, input: models.CreateBoxFolderInput): Promise<MutationAttempt<models.CreatedBoxItem>> {
    if (!validID(input.parentId, true) || !validName(input.name))
      return this.defect(emptyItem, 'Box source ID, destination ID, or name is invalid');
    return this.create(call, { path: '/2.0/folders', name: input.name, parentId: input.parentId,
      itemType: 'folder', branch: 'created', empty: emptyItem, decode: raw => createdItem(raw, 'folder', input.parentId, input.name) });
  }
}

/** Copy a Box file to a parent folder under an explicit name. */
export class CopyFileOperation extends WriteOperation<models.CopyBoxFileInput, models.CreatedBoxItem> {
  protected readonly operation = 'copyFile';
  protected readonly contract = contracts.CopyFileDefinition;

  /** Copy a Box file to a parent folder under an explicit name. */
  override async invoke(call: Call, input: models.CopyBoxFileInput): Promise<MutationAttempt<models.CreatedBoxItem>> {
    if (!validID(input.fileId) || !validID(input.parentId, true) || !validName(input.name))
      return this.defect(emptyItem, 'Box source ID, destination ID, or name is invalid');
    return this.create(call, { path: `/2.0/files/${input.fileId}/copy`, name: input.name, parentId: input.parentId,
      itemType: 'file', branch: 'copied', empty: emptyItem, decode: raw => createdItem(raw, 'file', input.parentId, input.name) });
  }
}

/** Copy a Box folder to a parent folder under an explicit name. */
export class CopyFolderOperation extends WriteOperation<models.CopyBoxFolderInput, models.CreatedBoxItem> {
  protected readonly operation = 'copyFolder';
  protected readonly contract = contracts.CopyFolderDefinition;

  /** Copy a Box folder to a parent folder under an explicit name. */
  override async invoke(call: Call, input: models.CopyBoxFolderInput): Promise<MutationAttempt<models.CreatedBoxItem>> {
    if (!validID(input.folderId) || !validID(input.parentId, true) || !validName(input.name))
      return this.defect(emptyItem, 'Box source ID, destination ID, or name is invalid');
    return this.create(call, { path: `/2.0/folders/${input.folderId}/copy`, name: input.name, parentId: input.parentId,
      itemType: 'folder', branch: 'copied', empty: emptyItem, decode: raw => createdItem(raw, 'folder', input.parentId, input.name) });
  }
}

/** Rename or move a file, or create or change its shared link. */
export class UpdateFileOperation extends ChangeItem<models.UpdateBoxFileInput> {
  protected readonly operation = 'updateFile';
  protected readonly contract = contracts.UpdateFileDefinition;

  /** Rename or move a file, or create or change its shared link. */
  override async invoke(call: Call, input: models.UpdateBoxFileInput): Promise<MutationAttempt<models.UpdatedBoxItem>> {
    const { fileId, name = '', parentId = '', sharedLinkAccess = '' } = input;
    if (!validID(fileId) || !validUpdate(name, parentId, sharedLinkAccess))
      return this.defect(emptyUpdatedItem, 'Box item ID or update fields are invalid');
    return this.update(call, 'file', fileId, 'updated', name, parentId, sharedLinkAccess);
  }
}

/** Rename or move a folder, or create or change its shared link. */
export class UpdateFolderOperation extends ChangeItem<models.UpdateBoxFolderInput> {
  protected readonly operation = 'updateFolder';
  protected readonly contract = contracts.UpdateFolderDefinition;

  /** Rename or move a folder, or create or change its shared link. */
  override async invoke(call: Call, input: models.UpdateBoxFolderInput): Promise<MutationAttempt<models.UpdatedBoxItem>> {
    const { folderId, name = '', parentId = '', sharedLinkAccess = '' } = input;
    if (!validID(folderId) || !validUpdate(name, parentId, sharedLinkAccess))
      return this.defect(emptyUpdatedItem, 'Box item ID or update fields are invalid');
    return this.update(call, 'folder', folderId, 'updated', name, parentId, sharedLinkAccess);
  }
}

/** Create or replace a Box file's shared link access. */
export class ShareFileOperation extends ChangeItem<models.ShareBoxFileInput> {
  protected readonly operation = 'shareFile';
  protected readonly contract = contracts.ShareFileDefinition;

  /** Create or replace a Box file's shared link access. */
  override async invoke(call: Call, input: models.ShareBoxFileInput): Promise<MutationAttempt<models.UpdatedBoxItem>> {
    if (!validID(input.fileId) || !accessLevels.has(input.access))
      return this.defect(emptyUpdatedItem, 'Box item ID or shared link access is invalid');
    return this.update(call, 'file', input.fileId, 'shared', '', '', input.access);
  }
}

/** Create or replace a Box folder's shared link access. */
export class ShareFolderOperation extends ChangeItem<models.ShareBoxFolderInput> {
  protected readonly operation = 'shareFolder';
  protected readonly contract = contracts.ShareFolderDefinition;

  /** Create or replace a Box folder's shared link access. */
  override async invoke(call: Call, input: models.ShareBoxFolderInput): Promise<MutationAttempt<models.UpdatedBoxItem>> {
    if (!validID(input.folderId) || !accessLevels.has(input.access))
      return this.defect(emptyUpdatedItem, 'Box item ID or shared link access is invalid');
    return this.update(call, 'folder', input.folderId, 'shared', '', '', input.access);
  }
}

/** Upload one new bounded file under a Box folder. */
export class CreateFileOperation extends WriteOperation<models.CreateBoxFileInput, models.CreatedBoxFile> {
  protected readonly operation = 'createFile';
  protected readonly contract = contracts.CreateFileDefinition;

  /** Upload one new bounded file under a Box folder. */
  override async invoke(call: Call, input: models.CreateBoxFileInput): Promise<MutationAttempt<models.CreatedBoxFile>> {
    if (!validID(input.parentId, true) || !validName(input.name))
      return this.defect(emptyCreatedFile, 'Box parent ID or file name is invalid');
    const content = boundedUpload(input.contentBase64, this.client.maxUploadBytes);
    if (!content) return this.defect(emptyCreatedFile, 'Box upload content must be bounded nonempty Base64');
    const digest = createHash('sha1').update(content).digest('hex').toUpperCase();
    return this.create(call, { path: '/2.0/files/content', name: input.name, parentId: input.parentId, itemType: 'file', file: { content, digest },
      branch: 'created', empty: emptyCreatedFile, decode: raw => createdFile(raw, input.parentId, input.name, digest, content.length),
    });
  }
}

/** Retrieve one Box file's metadata. */
export class GetFileOperation extends ReadOperation<models.GetFileInput, models.BoxFile> {
  protected readonly operation = 'getFile';
  protected readonly contract = contracts.GetFileDefinition;

  /** Retrieve one Box file's metadata. */
  override async invoke(call: Call, input: models.GetFileInput): Promise<QueryAttempt<models.BoxFile>> {
    const empty = { id: '', type: '', name: '', size: 0, sha1: '' };
    if (!validID(input.fileId)) return this.defect(empty, 'Box file ID must contain decimal digits');
    return this.read(call, `/2.0/files/${input.fileId}?fields=id,type,name,sha1,size`, empty, 'found', raw => {
      const file = fileFields(raw);
      if (file.id !== input.fileId || file.type !== 'file' || !file.name || integerValue(file.size) < 0n)
        throw new TypeError('Box file metadata is invalid');
      return file;
    });
  }
}

/** Retrieve one Box folder's metadata. */
export class GetFolderOperation extends ReadOperation<models.GetFolderInput, models.BoxFolder> {
  protected readonly operation = 'getFolder';
  protected readonly contract = contracts.GetFolderDefinition;

  /** Retrieve one Box folder's metadata. */
  override async invoke(call: Call, input: models.GetFolderInput): Promise<QueryAttempt<models.BoxFolder>> {
    const empty = { id: '', type: '', name: '' };
    if (!validID(input.folderId, true)) return this.defect(empty, 'Box folder ID must contain decimal digits');
    return this.read(call, `/2.0/folders/${input.folderId}?fields=id,type,name`, empty, 'found', raw => {
      const folder = identity(object(raw));
      if (folder.id !== input.folderId || folder.type !== 'folder' || !folder.name)
        throw new TypeError('Box folder metadata is invalid');
      return folder;
    });
  }
}

/** List one page of files and folders in a Box folder. */
export class ListFolderItemsOperation extends ReadOperation<models.ListFolderItemsInput, models.BoxItemPage> {
  protected readonly operation = 'listFolderItems';
  protected readonly contract = contracts.ListFolderItemsDefinition;

  /** List one page of files and folders in a Box folder. */
  override async invoke(call: Call, input: models.ListFolderItemsInput): Promise<QueryAttempt<models.BoxItemPage>> {
    const { folderId, limit = 0, offset = 0 } = input;
    if (!validID(folderId, true) || !validPage(limit, offset, 1000))
      return this.defect(emptyPage, 'Box folder ID or page bounds are invalid');
    return this.read(call, withQuery(`/2.0/folders/${folderId}/items`, pageParameters(limit, offset)), emptyPage, 'listed', itemPage);
  }
}

/** Search accessible Box files by a text query. */
export class SearchFilesOperation extends ReadOperation<models.SearchFilesInput, models.BoxItemPage> {
  protected readonly operation = 'searchFiles';
  protected readonly contract = contracts.SearchFilesDefinition;

  /** Search accessible Box files by a text query. */
  override async invoke(call: Call, input: models.SearchFilesInput): Promise<QueryAttempt<models.BoxItemPage>> {
    const { query, limit = 0, offset = 0 } = input;
    if (!query.trim() || !validPage(limit, offset, 200))
      return this.defect(emptyPage, 'Box search query or page bounds are invalid');
    const path = withQuery('/2.0/search', { query, type: 'file', ...pageParameters(limit, offset) });
    return this.read(call, path, emptyPage, 'found', itemPage, false);
  }
}

/** Search accessible Box folders by a text query. */
export class SearchFoldersOperation extends ReadOperation<models.SearchFoldersInput, models.BoxItemPage> {
  protected readonly operation = 'searchFolders';
  protected readonly contract = contracts.SearchFoldersDefinition;

  /** Search accessible Box folders by a text query. */
  override async invoke(call: Call, input: models.SearchFoldersInput): Promise<QueryAttempt<models.BoxItemPage>> {
    const { query, limit = 0, offset = 0 } = input;
    if (!query.trim() || !validPage(limit, offset, 200))
      return this.defect(emptyPage, 'Box search query or page bounds are invalid');
    const path = withQuery('/2.0/search', { query, type: 'folder', ...pageParameters(limit, offset) });
    return this.read(call, path, emptyPage, 'found', itemPage, false);
  }
}

/** Delete one Box file by ID. */
export class DeleteFileOperation extends WriteOperation<models.DeleteFileInput, models.DeletedBoxItem> {
  protected readonly operation = 'deleteFile';
  protected readonly contract = contracts.DeleteFileDefinition;

  /** Delete one Box file by ID. */
  override async invoke(call: Call, input: models.DeleteFileInput): Promise<MutationAttempt<models.DeletedBoxItem>> {
    const id = input.fileId;
    if (!validID(id)) return this.defect({ id: '' }, 'Box item ID is invalid');
    return this.write(call, { method: 'DELETE', path: `/2.0/files/${id}`, empty: { id: '' },
      branch: 'deleted', decode: () => ({ id }) });
  }
}

/** Delete one empty Box folder by ID. */
export class DeleteFolderOperation extends WriteOperation<models.DeleteFolderInput, models.DeletedBoxItem> {
  protected readonly operation = 'deleteFolder';
  protected readonly contract = contracts.DeleteFolderDefinition;

  /** Delete one empty Box folder by ID. */
  override async invoke(call: Call, input: models.DeleteFolderInput): Promise<MutationAttempt<models.DeletedBoxItem>> {
    const id = input.folderId;
    if (!validID(id)) return this.defect({ id: '' }, 'Box item ID is invalid');
    return this.write(call, { method: 'DELETE', path: `/2.0/folders/${id}`, empty: { id: '' },
      branch: 'deleted', decode: () => ({ id }) });
  }
}

async function recordRefusal(fence: Fence): Promise<boolean> {
  try { await fence.recordCanResend(); return true; } catch { return false; }
}

function notFound(): Problem {
  return { branch: 'notFound', kind: 'NOT_FOUND', message: 'Box item was not found' };
}

function rejected(status: number): Problem {
  return { branch: 'providerRejected', kind: 'PROVIDER_REJECTION', message: `Box rejected HTTP ${status}` };
}

function commonProblem(exchange: BoxExchange, write: boolean): Problem | undefined {
  if (exchange.error === 'credential') {
    if (write && exchange.status) return { kind: 'AUTHENTICATION', message: 'Box response contained credential material' };
    return { branch: 'defect', kind: 'AUTHENTICATION', message: 'Box credentials are unavailable or invalid' };
  }
  if (exchange.error === 'request' || exchange.error === 'refresh')
    return { kind: 'AVAILABILITY', message: 'Box provider request failed' };
  if (exchange.status === 429 || exchange.status === 408 || exchange.status >= 500)
    return { kind: exchange.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY',
      message: 'Box provider is temporarily unavailable', delay: exchange.retryAfterMs };
  return undefined;
}

function definiteRefusal(exchange: BoxExchange): boolean {
  if (exchange.error || !refusalStatuses.has(exchange.status)) return false;
  try {
    const value = object(decodeResponse(exchange.body));
    const type = text(value, 'type');
    return Boolean(text(value, 'code')) && !text(value, 'id') && type !== 'file' && type !== 'folder';
  } catch { return false; }
}

function validID(value: string, root = false): boolean {
  return itemIDPattern.test(value) && (root || value !== '0');
}

function validName(value: string): boolean {
  return Boolean(value.trim()) && Buffer.byteLength(value) <= 255 && !value.includes('/');
}

function validUpdate(name: string, parent: string, access: string): boolean {
  return Boolean(name || parent || access) && (!name || Boolean(name.trim())) &&
    (!parent || validID(parent, true)) && (!access || accessLevels.has(access));
}

function validPage(limit: number, offset: number, maximum: number): boolean {
  return Number.isInteger(limit) && Number.isInteger(offset) && limit >= 0 && limit <= maximum &&
    offset >= 0 && offset <= 10_000;
}

function pageParameters(limit: number, offset: number): Record<string, string> {
  return { ...(limit ? { limit: String(limit) } : {}), ...(offset ? { offset: String(offset) } : {}) };
}

function withQuery(base: string, parameters: Record<string, string>): string {
  const query = new URLSearchParams(parameters);
  query.sort();
  const encoded = query.toString().replaceAll('*', '%2A').replaceAll('%7E', '~');
  return encoded ? base + '?' + encoded : base;
}

function boundedUpload(encoded: string, maximum: number): Uint8Array | undefined {
  if (Math.floor(Buffer.byteLength(encoded) / 4) * 3 > maximum) return undefined;
  const base64 = encoded.replace(/[\r\n]/g, '');
  const content = Buffer.from(base64, 'base64');
  if (!content.length || content.length > maximum || content.toString('base64') !== base64) return undefined;
  return content;
}

function decodeResponse(body: Uint8Array): unknown {
  return models.parseJSONNumberTokens(new TextDecoder('utf-8', { fatal: true }).decode(body));
}

function object(value: unknown): Document {
  if (value === null || typeof value !== 'object' || Array.isArray(value) ||
    (JSON as typeof JSON & { isRawJSON(value: unknown): boolean }).isRawJSON(value))
    throw new TypeError('expected a Box JSON object');
  return value as Document;
}

function nested(value: Document, key: string): Document {
  return value[key] == null ? {} : object(value[key]);
}

function text(value: Document, key: string): string {
  const field = value[key];
  if (field == null) return '';
  if (typeof field !== 'string') throw new TypeError(`invalid Box text field ${key}`);
  return field;
}

function integer(value: Document, key: string): models.SignedInteger {
  return models.decodeSignedInteger(value[key] ?? 0);
}

function integerValue(value: models.SignedInteger): bigint {
  return BigInt(typeof value === 'number' ? value : value.rawJSON);
}

function identity(value: Document): models.BoxItem {
  return { id: text(value, 'id'), type: text(value, 'type'), name: text(value, 'name') };
}

function fileFields(value: unknown): models.BoxFile {
  const raw = value === null ? {} : object(value);
  return { ...identity(raw), sha1: text(raw, 'sha1'), size: integer(raw, 'size') };
}

function entries(raw: Document): unknown[] {
  if (!Array.isArray(raw.entries)) throw new TypeError('Box entries are missing');
  return raw.entries;
}

function itemPage(raw: unknown): models.BoxItemPage & { entries: models.BoxItem[] } {
  const page = object(raw);
  const items = entries(page).map(entry => {
    const item = identity(object(entry));
    if (!validID(item.id, true) || !item.name || !['file', 'folder', 'web_link'].includes(item.type))
      throw new TypeError('Box page has an invalid item');
    return item;
  });
  const limit = integer(page, 'limit'), offset = integer(page, 'offset'), count = integer(page, 'total_count');
  if ([limit, offset, count].some(value => integerValue(value) < 0n)) throw new TypeError('Box page metadata is invalid');
  return { entries: items, limit, offset, total_count: count };
}

function createdItem(raw: unknown, itemType: ItemType, parent: string, name: string): models.CreatedBoxItem {
  const wire = object(raw);
  const item = identity(wire);
  const parentId = text(nested(wire, 'parent'), 'id');
  if (!validID(item.id) || item.type !== itemType || item.name !== name || parentId !== parent)
    throw new TypeError('Box created item differs from request');
  return { ...item, parentId };
}

function createdFile(raw: unknown, parentId: string, name: string, digest: string, size: number): models.CreatedBoxFile {
  const items = entries(object(raw));
  if (items.length !== 1) throw new TypeError('Box did not return one created file');
  const file = fileFields(items[0]);
  if (!validID(file.id) || file.type !== 'file' || file.name !== name ||
    file.sha1.toUpperCase() !== digest || integerValue(file.size) !== BigInt(size))
    throw new TypeError('Box created file differs from request');
  return { fileId: file.id, name, parentId, sha1: file.sha1.toUpperCase() };
}
