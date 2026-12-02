// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain,
  type Call, type Failure, type MutationAttempt, type MutationDefinition, type ReceiptDraft,
} from '@superdurable/connectors-sdk';
import { newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { object, parseProviderJSON, responseRetryAfter, type Client, type Exchange } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { decodeColumn, decodeNamedResource, decodeSheetRow, isValidID, readInteger } from './queries.js';

type Decoder<Output> = (input: unknown) => Output;
type Identity = { id: number };
type ProviderExchange = Awaited<ReturnType<Client['exchange']>>;

abstract class SmartsheetMutation<Input, Output> {
  constructor(
    protected readonly client: Client, protected readonly contract: MutationDefinition,
    protected readonly empty: () => Output,
  ) {}

  /** Return the generated mutation contract. */
  definition(): MutationDefinition { return this.contract; }

  /** Use the Dex identity for local correlation without a provider header. */
  idempotencyKey(callID: string, input: Input): string { void input; return callID; }

  protected invalid(message: string): MutationAttempt<Output> { return this.branch('defect', 'VALIDATION', message); }

  protected branch(name: string, kind: Failure['kind'], message: string): MutationAttempt<Output> {
    return newMutationBranch(name, this.empty(), {}, this.failure(kind, message));
  }

  protected retry(kind: Failure['kind'], message: string, delay = 0): MutationAttempt<Output> {
    return newMutationRetry(this.failure(kind, message), delay);
  }

  protected failure(kind: Failure['kind'], message: string): Failure {
    return { provider: 'smartsheet', operation: this.contract.operation.operationId, kind, message };
  }

  protected requestFailure(response: Extract<ProviderExchange, { failure: Failure }>): MutationAttempt<Output> {
    if (response.failure.kind === 'AUTHENTICATION') return this.branch('defect', 'AUTHENTICATION', 'Smartsheet credentials are unavailable');
    return this.retry('AVAILABILITY', 'Smartsheet write outcome is unknown', response.retryAfterMs);
  }

  protected unknownSafe(response: Exchange): MutationAttempt<Output> {
    if (isDefiniteRefusal(response)) {
      if (response.status === 404) return this.branch('notFound', 'NOT_FOUND', 'Smartsheet did not find the resource');
      return this.branch('providerRejected', 'PROVIDER_REJECTION', 'Smartsheet rejected the request');
    }
    return this.retry('AVAILABILITY', 'Smartsheet write outcome is unknown', responseRetryAfter(response));
  }
}

abstract class UpdateResource<Input, Output extends Identity> extends SmartsheetMutation<Input, Output> {
  protected async update(call: Call, path: string, payload: object, decode: Decoder<Output>): Promise<MutationAttempt<Output>> {
    const response = await this.client.exchange(call, path, 'PUT', payload);
    if ('failure' in response) return this.requestFailure(response);
    if (response.status !== 200) return this.unknownSafe(response);
    try {
      const result = decode(document(response));
      return newMutationBranch('updated', result, receipt(call, String(result.id)));
    } catch {
      return this.retry('PROTOCOL', 'Smartsheet returned invalid update confirmation');
    }
  }
}

abstract class DeleteResource<Input, Output> extends SmartsheetMutation<Input, Output> {
  protected async remove(call: Call, path: string, id: number, result: Output): Promise<MutationAttempt<Output>> {
    const response = await this.client.exchange(call, path, 'DELETE');
    if ('failure' in response) return this.requestFailure(response);
    if (response.status === 404 && call.context.attempt > 1 && isDefiniteRefusal(response)) {
      return newMutationBranch('deleted', result, receipt(call, String(id)));
    }
    if (response.status !== 200) return this.unknownSafe(response);
    try { successEnvelope(document(response)); }
    catch { return this.retry('PROTOCOL', 'Smartsheet returned invalid deletion confirmation'); }
    return newMutationBranch('deleted', result, receipt(call, String(id)));
  }
}

interface CreateRequest {
  path: string;
  payload: object;
  lookupParent: string;
  lookupSuffix?: string;
}

abstract class CreateResource<Input, Output extends Identity> extends SmartsheetMutation<Input, Output> {
  constructor(client: Client, contract: MutationDefinition, empty: () => Output, private readonly success = 'created') {
    super(client, contract, empty);
  }

  protected async create(
    call: Call, request: CreateRequest, decodeResult: Decoder<Output>, decodeLookup: Decoder<Output>,
    confirms: (resource: Output, savedID: string) => boolean,
  ): Promise<MutationAttempt<Output>> {
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(this.contract);
    let fence: Fence;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
    catch { return this.branch('defect', 'LOCAL_DEFECT', 'Smartsheet create checkpoint unavailable'); }
    const decision = await fence.decide();
    if (decision.kind === 'failClosed') return this.retry('AVAILABILITY', 'Smartsheet create checkpoint unavailable');
    const savedID = decision.marker?.providerId;
    if (savedID && /^\d{1,16}$/.test(savedID) && isValidID(Number(savedID))) {
      const lookup = await this.client.exchange(call, `${request.lookupParent}/${savedID}${request.lookupSuffix ?? ''}`);
      if (!('failure' in lookup) && lookup.status === 200) {
        const result = decodeResource(lookup, decodeLookup);
        if (result && confirms(result, savedID)) return newMutationBranch(this.success, result, receipt(call, savedID));
      }
    }
    if (decision.kind === 'readBackRequired') return this.uncertain(receipt(call, ''));
    const prior = decision.priorSendUpperBound ?? 0;
    let response: ProviderExchange;
    try { response = await fence.dispatch(signal => this.client.exchange(call, request.path, 'POST', request.payload, signal)); }
    catch { return this.retry('AVAILABILITY', 'Smartsheet dispatch could not be checkpointed'); }
    if ('failure' in response) {
      if (response.failure.kind === 'AUTHENTICATION') return this.requestFailure(response);
      return this.unknown(prior, maxSends, response.retryAfterMs);
    }
    const delay = responseRetryAfter(response);
    if (response.status === 429 || response.status === 503) {
      await allowResend(fence);
      return this.retry('RATE_LIMIT', 'Smartsheet temporarily refused creation', delay);
    }
    if (response.status !== 200 && response.status !== 201) {
      if (prior === 0 && isDefiniteRefusal(response)) {
        await allowResend(fence);
        return this.branch('providerRejected', 'PROVIDER_REJECTION', 'Smartsheet rejected creation');
      }
      return this.unknown(prior, maxSends, delay);
    }
    const result = decodeResource(response, decodeResult);
    if (!result) return this.unknown(prior, maxSends, delay);
    try { await fence.recordProviderId(String(result.id)); }
    catch { /* Retain the successful response after a lost checkpoint. */ }
    return newMutationBranch(this.success, result, receipt(call, String(result.id)));
  }

  private unknown(prior: number, maxSends: number, delay: number): MutationAttempt<Output> {
    if (prior + 1 < maxSends) return this.retry('AVAILABILITY', 'Smartsheet create outcome is unknown', delay);
    return this.uncertain({});
  }

  private uncertain(draft: ReceiptDraft): MutationAttempt<Output> {
    return newMutationUncertain(this.empty(), this.failure('AVAILABILITY', 'Smartsheet creation cannot be confirmed'), draft);
  }
}

/** Add a row with text cells and a durable send cap. */
export class AddRowOperation extends CreateResource<models.AddRowInput, models.SheetRow> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.AddRowDefinition, emptyRow, 'added'); }

  /** Create a row, confirming saved rows before a resend. */
  async invoke(call: Call, input: models.AddRowInput): Promise<MutationAttempt<models.SheetRow>> {
    if (!isValidID(input.sheetId) || !isValidCells(input.cells)) return this.invalid('sheet ID or row cells are invalid');
    const path = `/sheets/${input.sheetId}/rows`;
    return this.create(call, { path, lookupParent: path, payload: [{ cells: cellPayload(input.cells) }] }, rowResult,
      decodeSheetRow, row => cellsMatch(row, input.cells));
  }
}

/** Set one row's cell values. */
export class UpdateRowOperation extends UpdateResource<models.UpdateRowInput, models.SheetRow> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.UpdateRowDefinition, emptyRow); }

  /** Write the supplied text cells as absolute values. */
  async invoke(call: Call, input: models.UpdateRowInput): Promise<MutationAttempt<models.SheetRow>> {
    if (!isValidID(input.sheetId) || !isValidID(input.rowId) || !isValidCells(input.cells)) return this.invalid('sheet ID, row ID, or cells are invalid');
    return this.update(call, `/sheets/${input.sheetId}/rows`, [{ id: input.rowId, cells: cellPayload(input.cells) }], rowResult);
  }
}

/** Delete one row and confirm the requested removal. */
export class DeleteRowOperation extends DeleteResource<models.DeleteRowInput, models.DeleteRowOutput> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.DeleteRowDefinition, () => ({ rowId: 0 })); }

  /** Delete the selected row. */
  async invoke(call: Call, input: models.DeleteRowInput): Promise<MutationAttempt<models.DeleteRowOutput>> {
    if (!isValidID(input.sheetId) || !isValidID(input.rowId)) return this.invalid('sheet ID or row ID is invalid');
    return this.remove(call, `/sheets/${input.sheetId}/rows?ids=${input.rowId}`, input.rowId, { rowId: input.rowId });
  }
}

abstract class CreateSheet<Input> extends CreateResource<Input, models.SheetSummary> {
  constructor(client: Client, contract: MutationDefinition) { super(client, contract, emptyNamedResource); }

  protected async inParent(call: Call, path: string, name: string, columnTitle: string): Promise<MutationAttempt<models.SheetSummary>> {
    const title = trim(columnTitle);
    name = trim(name);
    if (!isValidText(name, 255) || !isValidText(title, 255)) return this.invalid('sheet name or primary column title is invalid');
    return this.create(call, { path, lookupParent: '/sheets', payload: {
      name, columns: [{ title, primary: true, type: 'TEXT_NUMBER' }],
    } }, namedResult, decodeNamedResource, (sheet, savedID) => sheet.name === name && String(sheet.id) === savedID);
  }
}

/** Create a sheet with a primary text column in a workspace. */
export class CreateSheetInWorkspaceOperation extends CreateSheet<models.CreateSheetInWorkspaceInput> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.CreateSheetInWorkspaceDefinition); }

  /** Create the requested sheet in its workspace. */
  async invoke(call: Call, input: models.CreateSheetInWorkspaceInput): Promise<MutationAttempt<models.SheetSummary>> {
    if (!isValidID(input.workspaceId)) return this.invalid('workspace ID is invalid');
    return this.inParent(call, `/workspaces/${input.workspaceId}/sheets`, input.name, input.primaryColumnTitle);
  }
}

/** Create a sheet with a primary text column in a folder. */
export class CreateSheetInFolderOperation extends CreateSheet<models.CreateSheetInFolderInput> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.CreateSheetInFolderDefinition); }

  /** Create the requested sheet in its folder. */
  async invoke(call: Call, input: models.CreateSheetInFolderInput): Promise<MutationAttempt<models.SheetSummary>> {
    if (!isValidID(input.folderId)) return this.invalid('folder ID is invalid');
    return this.inParent(call, `/folders/${input.folderId}/sheets`, input.name, input.primaryColumnTitle);
  }
}

/** Add one text/number column at a zero-based index. */
export class AddColumnOperation extends CreateResource<models.AddColumnInput, models.ColumnSummary> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.AddColumnDefinition, emptyColumn, 'added'); }

  /** Add and confirm a column. */
  async invoke(call: Call, input: models.AddColumnInput): Promise<MutationAttempt<models.ColumnSummary>> {
    const title = trim(input.title);
    if (!isValidID(input.sheetId) || !isValidText(title, 50) || !Number.isSafeInteger(input.index) || input.index < 0) {
      return this.invalid('column input is invalid');
    }
    const path = `/sheets/${input.sheetId}/columns`;
    return this.create(call, { path, lookupParent: path, payload: [{ title, type: 'TEXT_NUMBER', index: input.index }] },
      columnArrayResult, decodeColumn, (column, savedID) => column.title === title && String(column.id) === savedID);
  }
}

/** Rename a column without changing its type. */
export class UpdateColumnOperation extends UpdateResource<models.UpdateColumnInput, models.ColumnSummary> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.UpdateColumnDefinition, emptyColumn); }

  /** Set an absolute column title. */
  async invoke(call: Call, input: models.UpdateColumnInput): Promise<MutationAttempt<models.ColumnSummary>> {
    const title = trim(input.title);
    if (!isValidID(input.sheetId) || !isValidID(input.columnId) || !isValidText(title, 50)) return this.invalid('column input is invalid');
    return this.update(call, `/sheets/${input.sheetId}/columns/${input.columnId}`, { title }, columnResult);
  }
}

/** Delete one column from a sheet. */
export class DeleteColumnOperation extends DeleteResource<models.DeleteColumnInput, models.DeleteColumnOutput> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.DeleteColumnDefinition, () => ({ columnId: 0 })); }

  /** Delete the selected column. */
  async invoke(call: Call, input: models.DeleteColumnInput): Promise<MutationAttempt<models.DeleteColumnOutput>> {
    if (!isValidID(input.sheetId) || !isValidID(input.columnId)) return this.invalid('column ID is invalid');
    return this.remove(call, `/sheets/${input.sheetId}/columns/${input.columnId}`, input.columnId, { columnId: input.columnId });
  }
}

abstract class CreateFolder<Input> extends CreateResource<Input, models.FolderSummary> {
  constructor(client: Client, contract: MutationDefinition) { super(client, contract, emptyNamedResource); }

  protected async inParent(call: Call, path: string, name: string): Promise<MutationAttempt<models.FolderSummary>> {
    name = trim(name);
    if (!isValidText(name, 50)) return this.invalid('folder name is invalid');
    return this.create(call, { path, lookupParent: '/folders', lookupSuffix: '/metadata', payload: { name } },
      namedResult, decodeNamedResource, (folder, savedID) => folder.name === name && String(folder.id) === savedID);
  }
}

/** Create a folder directly in a workspace. */
export class CreateFolderInWorkspaceOperation extends CreateFolder<models.CreateFolderInWorkspaceInput> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.CreateFolderInWorkspaceDefinition); }

  /** Create the folder in the selected workspace. */
  async invoke(call: Call, input: models.CreateFolderInWorkspaceInput): Promise<MutationAttempt<models.FolderSummary>> {
    if (!isValidID(input.workspaceId)) return this.invalid('workspace ID is invalid');
    return this.inParent(call, `/workspaces/${input.workspaceId}/folders`, input.name);
  }
}

/** Create a folder below another folder. */
export class CreateFolderInFolderOperation extends CreateFolder<models.CreateFolderInFolderInput> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.CreateFolderInFolderDefinition); }

  /** Create the folder under its selected parent. */
  async invoke(call: Call, input: models.CreateFolderInFolderInput): Promise<MutationAttempt<models.FolderSummary>> {
    if (!isValidID(input.folderId)) return this.invalid('parent folder ID is invalid');
    return this.inParent(call, `/folders/${input.folderId}/folders`, input.name);
  }
}

/** Create one named workspace. */
export class CreateWorkspaceOperation extends CreateResource<models.CreateWorkspaceInput, models.WorkspaceSummary> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.CreateWorkspaceDefinition, emptyNamedResource); }

  /** Create a workspace, checking saved identity before any resend. */
  async invoke(call: Call, input: models.CreateWorkspaceInput): Promise<MutationAttempt<models.WorkspaceSummary>> {
    const name = trim(input.name);
    if (!isValidText(name, 255)) return this.invalid('workspace name is invalid');
    return this.create(call, { path: '/workspaces', lookupParent: '/workspaces', lookupSuffix: '/metadata', payload: { name } },
      namedResult, decodeNamedResource, (workspace, savedID) => workspace.name === name && String(workspace.id) === savedID);
  }
}


/** Rename one Smartsheet sheet. */
export class UpdateSheetOperation extends UpdateResource<models.UpdateSheetInput, models.SheetSummary> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.UpdateSheetDefinition, emptyNamedResource); }

  /** Set an absolute sheet name. */
  async invoke(call: Call, input: models.UpdateSheetInput): Promise<MutationAttempt<models.SheetSummary>> {
    const name = trim(input.name);
    if (!isValidID(input.sheetId) || !isValidText(name, 255)) return this.invalid('sheet ID or name is invalid');
    return this.update(call, `/sheets/${input.sheetId}`, { name }, namedResult);
  }
}

/** Delete one Smartsheet sheet. */
export class DeleteSheetOperation extends DeleteResource<models.DeleteSheetInput, models.DeleteSheetOutput> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.DeleteSheetDefinition, () => ({ sheetId: 0 })); }

  /** Delete the selected sheet. */
  async invoke(call: Call, input: models.DeleteSheetInput): Promise<MutationAttempt<models.DeleteSheetOutput>> {
    const id = input.sheetId;
    if (!isValidID(id)) return this.invalid('sheet ID is invalid');
    return this.remove(call, `/sheets/${id}`, id, { sheetId: id });
  }
}


/** Rename one Smartsheet folder. */
export class UpdateFolderOperation extends UpdateResource<models.UpdateFolderInput, models.FolderSummary> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.UpdateFolderDefinition, emptyNamedResource); }

  /** Set an absolute folder name. */
  async invoke(call: Call, input: models.UpdateFolderInput): Promise<MutationAttempt<models.FolderSummary>> {
    const name = trim(input.name);
    if (!isValidID(input.folderId) || !isValidText(name, 50)) return this.invalid('folder ID or name is invalid');
    return this.update(call, `/folders/${input.folderId}`, { name }, namedResult);
  }
}

/** Delete one Smartsheet folder. */
export class DeleteFolderOperation extends DeleteResource<models.DeleteFolderInput, models.DeleteFolderOutput> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.DeleteFolderDefinition, () => ({ folderId: 0 })); }

  /** Delete the selected folder. */
  async invoke(call: Call, input: models.DeleteFolderInput): Promise<MutationAttempt<models.DeleteFolderOutput>> {
    const id = input.folderId;
    if (!isValidID(id)) return this.invalid('folder ID is invalid');
    return this.remove(call, `/folders/${id}`, id, { folderId: id });
  }
}


/** Rename one Smartsheet workspace. */
export class UpdateWorkspaceOperation extends UpdateResource<models.UpdateWorkspaceInput, models.WorkspaceSummary> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.UpdateWorkspaceDefinition, emptyNamedResource); }

  /** Set an absolute workspace name. */
  async invoke(call: Call, input: models.UpdateWorkspaceInput): Promise<MutationAttempt<models.WorkspaceSummary>> {
    const name = trim(input.name);
    if (!isValidID(input.workspaceId) || !isValidText(name, 255)) return this.invalid('workspace ID or name is invalid');
    return this.update(call, `/workspaces/${input.workspaceId}`, { name }, namedResult);
  }
}

/** Delete one Smartsheet workspace. */
export class DeleteWorkspaceOperation extends DeleteResource<models.DeleteWorkspaceInput, models.DeleteWorkspaceOutput> {
  /** Bind the provider client. */
  constructor(client: Client) { super(client, definitions.DeleteWorkspaceDefinition, () => ({ workspaceId: 0 })); }

  /** Delete the selected workspace. */
  async invoke(call: Call, input: models.DeleteWorkspaceInput): Promise<MutationAttempt<models.DeleteWorkspaceOutput>> {
    const id = input.workspaceId;
    if (!isValidID(id)) return this.invalid('workspace ID is invalid');
    return this.remove(call, `/workspaces/${id}`, id, { workspaceId: id });
  }
}

function receipt(call: Call, providerObjectId: string): ReceiptDraft {
  return { callId: call.id, idempotencyKey: call.idempotencyKey, provider: 'smartsheet', providerObjectId };
}

function document(response: Exchange): unknown {
  if (response.tooLarge || response.interrupted) throw new TypeError('incomplete Smartsheet response');
  return parseProviderJSON(Buffer.from(response.body).toString('utf8'));
}

function decodeResource<Output>(response: Exchange, decode: Decoder<Output>): Output | undefined {
  try { return decode(document(response)); }
  catch { return undefined; }
}

const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

function isDefiniteRefusal(response: Exchange): boolean {
  if (!refusalStatuses.has(response.status)) return false;
  try {
    const envelope = object(document(response));
    const errorCode = rawInt64(envelope.errorCode);
    return errorCode !== 0n && typeof envelope.message === 'string' && envelope.message !== '' && !Object.hasOwn(envelope, 'result');
  } catch { return false; }
}

function rawInt64(value: unknown): bigint {
  const nativeJSON = JSON as typeof JSON & { isRawJSON(value: unknown): value is { rawJSON: string } };
  if (!nativeJSON.isRawJSON(value) || value.rawJSON.length > 20 || !/^-?(?:0|[1-9][0-9]*)$/.test(value.rawJSON)) {
    throw new TypeError('expected a signed 64-bit integer');
  }
  const number = BigInt(value.rawJSON);
  if (BigInt.asIntN(64, number) !== number) throw new TypeError('integer out of range');
  return number;
}

async function allowResend(fence: Fence): Promise<void> {
  try { await fence.recordCanResend(); }
  catch { /* A lost checkpoint fails closed on the next attempt. */ }
}

function successEnvelope(value: unknown): Record<string, unknown> {
  const envelope = object(value);
  if (rawInt64(envelope.resultCode) !== 0n || envelope.message !== 'SUCCESS') throw new TypeError('invalid Smartsheet success envelope');
  return envelope;
}

function singleResult(value: unknown): unknown {
  if (!Array.isArray(value) || value.length !== 1) throw new TypeError('expected one Smartsheet result');
  return value[0];
}

function rowResult(value: unknown): models.SheetRow {
  const envelope = object(value);
  if (envelope.resultCode != null && rawInt64(envelope.resultCode) !== 0n) throw new TypeError('invalid Smartsheet row result');
  return decodeSheetRow(singleResult(envelope.result));
}

function columnArrayResult(value: unknown): models.ColumnSummary { return decodeColumn(singleResult(successEnvelope(value).result)); }
function columnResult(value: unknown): models.ColumnSummary { return decodeColumn(successEnvelope(value).result); }
function namedResult(value: unknown): { id: number; name: string } { return decodeNamedResource(successEnvelope(value).result); }

function emptyNamedResource() { return { id: 0, name: '' }; }
function emptyRow(): models.SheetRow { return { id: 0, cells: [] }; }
function emptyColumn(): models.ColumnSummary { return { id: 0, title: '', type: '' }; }

function trim(value: string): string { return value.replace(/^\p{White_Space}+|\p{White_Space}+$/gu, ''); }

function isValidText(value: string, maximum: number): boolean {
  return typeof value === 'string' && value.length > 0 && !/\p{Cs}/u.test(value) && Buffer.byteLength(value) <= maximum;
}

function isValidCells(cells: models.RowCellInput[] | null): boolean {
  if (!cells?.length || cells.length > 1000) return false;
  const columns = new Set<number>();
  for (const cell of cells) {
    if (!isValidID(cell.columnId) || columns.has(cell.columnId) || !isValidText(cell.value, 4000)) return false;
    columns.add(cell.columnId);
  }
  return true;
}

function cellPayload(cells: models.RowCellInput[] | null): models.RowCellInput[] {
  return (cells ?? []).map(({ columnId, value }) => ({ columnId, value }));
}

function cellsMatch(row: models.SheetRow, requested: models.RowCellInput[] | null): boolean {
  const values = new Map<number, string>();
  for (const cell of row.cells ?? []) {
    try {
      const entry = object(cell);
      if (typeof entry.value === 'string' || entry.value == null) values.set(readInteger(entry.columnId), entry.value ?? '');
    } catch { /* Cell metadata can contain other provider value shapes. */ }
  }
  return (requested ?? []).every(cell => values.get(cell.columnId) === cell.value);
}
