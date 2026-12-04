// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash } from 'node:crypto';
import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type CallID, type Failure, type IdempotencyKey, type Mutation, type MutationAttempt,
  type MutationDefinition, type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';

import { goPathEscape, type SpreadsheetClient, type SpreadsheetExchange } from './client.js';
import { firstRowNumber, quoteSheet } from './operations.js';
import { GetSpreadsheetDefinition, CreateSpreadsheetDefinition, DeleteSpreadsheetDefinition, CreateSheetDefinition, DeleteSheetDefinition, ClearValuesDefinition, AppendRowDefinition, UpdateRowDefinition } from './generated/definitions.js';
import type { Credentials, AppendRowInput, ClearValuesInput, ClearedValues, CreateSheetInput, CreateSpreadsheetInput, DeleteSheetInput, DeleteSpreadsheetInput, DeletedSheet, DeletedSpreadsheet, GetSpreadsheetInput, RowWriteResult, SpreadsheetInfo, SpreadsheetTab, UpdateRowInput } from './generated/models.js';


/** Read the title and tab identities of a spreadsheet. */
export class GetSpreadsheetOperation implements Query<GetSpreadsheetInput, SpreadsheetInfo> {
  /** Bind a validated client. */
  constructor(private readonly client: SpreadsheetClient) {}
  /** Return the manifest-generated operation definition. */
  definition(): QueryDefinition { return GetSpreadsheetDefinition; }

  /** Read the title and tab identities of a spreadsheet. */
  async invoke(call: Call, input: GetSpreadsheetInput): Promise<QueryAttempt<SpreadsheetInfo>> {
    return getSpreadsheet(this.client, call, input);
  }
}


/** Create a spreadsheet with the supplied title. */
export class CreateSpreadsheetOperation implements Mutation<CreateSpreadsheetInput, SpreadsheetInfo> {
  /** Bind a validated client. */
  constructor(private readonly client: SpreadsheetClient) {}
  /** Return the manifest-generated operation definition. */
  definition(): MutationDefinition { return CreateSpreadsheetDefinition; }

  /** Correlate retries through the stable Dex call ID. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Create a spreadsheet with the supplied title. */
  async invoke(call: Call, input: CreateSpreadsheetInput): Promise<MutationAttempt<SpreadsheetInfo>> {
    return createSpreadsheet(this.client, call, input);
  }
}


/** Delete an app-accessible spreadsheet. */
export class DeleteSpreadsheetOperation implements Mutation<DeleteSpreadsheetInput, DeletedSpreadsheet> {
  /** Bind a validated client. */
  constructor(private readonly client: SpreadsheetClient) {}
  /** Return the manifest-generated operation definition. */
  definition(): MutationDefinition { return DeleteSpreadsheetDefinition; }

  /** Correlate retries through the stable Dex call ID. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Delete an app-accessible spreadsheet. */
  async invoke(call: Call, input: DeleteSpreadsheetInput): Promise<MutationAttempt<DeletedSpreadsheet>> {
    return deleteSpreadsheet(this.client, call, input);
  }
}


/** Create a tab with a stable numeric identity. */
export class CreateSheetOperation implements Mutation<CreateSheetInput, SpreadsheetTab> {
  /** Bind a validated client. */
  constructor(private readonly client: SpreadsheetClient) {}
  /** Return the manifest-generated operation definition. */
  definition(): MutationDefinition { return CreateSheetDefinition; }

  /** Correlate retries through the stable Dex call ID. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Create a tab with a stable numeric identity. */
  async invoke(call: Call, input: CreateSheetInput): Promise<MutationAttempt<SpreadsheetTab>> {
    return createSheet(this.client, call, input);
  }
}


/** Delete a tab by its stable numeric identity. */
export class DeleteSheetOperation implements Mutation<DeleteSheetInput, DeletedSheet> {
  /** Bind a validated client. */
  constructor(private readonly client: SpreadsheetClient) {}
  /** Return the manifest-generated operation definition. */
  definition(): MutationDefinition { return DeleteSheetDefinition; }

  /** Correlate retries through the stable Dex call ID. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Delete a tab by its stable numeric identity. */
  async invoke(call: Call, input: DeleteSheetInput): Promise<MutationAttempt<DeletedSheet>> {
    return deleteSheet(this.client, call, input);
  }
}


/** Clear the cell values in one spreadsheet range. */
export class ClearValuesOperation implements Mutation<ClearValuesInput, ClearedValues> {
  /** Bind a validated client. */
  constructor(private readonly client: SpreadsheetClient) {}
  /** Return the manifest-generated operation definition. */
  definition(): MutationDefinition { return ClearValuesDefinition; }

  /** Correlate retries through the stable Dex call ID. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Clear the cell values in one spreadsheet range. */
  async invoke(call: Call, input: ClearValuesInput): Promise<MutationAttempt<ClearedValues>> {
    return clearValues(this.client, call, input);
  }
}


/** Append a row of raw cell values. */
export class AppendRowOperation implements Mutation<AppendRowInput, RowWriteResult> {
  /** Bind a validated client. */
  constructor(private readonly client: SpreadsheetClient) {}
  /** Return the manifest-generated operation definition. */
  definition(): MutationDefinition { return AppendRowDefinition; }

  /** Correlate retries through the stable Dex call ID. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Append a row of raw cell values. */
  async invoke(call: Call, input: AppendRowInput): Promise<MutationAttempt<RowWriteResult>> {
    return appendRow(this.client, call, input);
  }
}


/** Replace cell values at a known row position. */
export class UpdateRowOperation implements Mutation<UpdateRowInput, RowWriteResult> {
  /** Bind a validated client. */
  constructor(private readonly client: SpreadsheetClient) {}
  /** Return the manifest-generated operation definition. */
  definition(): MutationDefinition { return UpdateRowDefinition; }

  /** Correlate retries through the stable Dex call ID. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Replace cell values at a known row position. */
  async invoke(call: Call, input: UpdateRowInput): Promise<MutationAttempt<RowWriteResult>> {
    return updateRow(this.client, call, input);
  }
}


type Exchange = { exchange: SpreadsheetExchange; credential: Credentials };
const maxSheetId = 0x7fffffff;
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const emptySpreadsheet = (): SpreadsheetInfo => ({ spreadsheetId: '', title: '' });
const emptyTab = (): SpreadsheetTab => ({ sheetId: 0, title: '' });
const emptyRow = (): RowWriteResult => ({ rowNumber: 0, updatedRange: '' });

async function getSpreadsheet(client: SpreadsheetClient, call: Call, input: GetSpreadsheetInput): Promise<QueryAttempt<SpreadsheetInfo>> {
  const operation = 'getSpreadsheet';
  const empty = emptySpreadsheet();
  if (!validSpreadsheetId(input.spreadsheetId)) return queryBranch(client, operation, 'defect', empty, 'VALIDATION', 'spreadsheet ID is invalid');
  const resolved = await client.resolve(call);
  if (!resolved.credential) return resolved.reauthorization
    ? newQueryBranch('defect', empty, {}, resolved.failure) : newQueryRetry(resolved.failure!);
  const { exchange } = await client.request(call, resolved.credential, 'GET', input.spreadsheetId, '', {});
  if (exchange.isTooLarge) return queryBranch(client, operation, 'invalidResponse', empty, 'RESPONSE_TOO_LARGE', 'Google response exceeded the limit');
  const kind = retryStatus(exchange);
  if (kind) return newQueryRetry(client.failure(operation, kind, 'Google is temporarily unavailable'));
  if (exchange.status === 404) return queryBranch(client, operation, 'notFound', empty, 'NOT_FOUND', 'spreadsheet was not found');
  if (exchange.status !== 200) return queryBranch(client, operation, 'providerRejected', empty, 'PROVIDER_REJECTION', `Google rejected HTTP ${exchange.status}`);
  const value = spreadsheetInfo(exchange);
  if (!value || value.spreadsheetId !== input.spreadsheetId) {
    return queryBranch(client, operation, 'invalidResponse', empty, 'PROTOCOL', 'Google returned invalid spreadsheet metadata');
  }
  return newQueryBranch('found', value);
}

async function createSpreadsheet(client: SpreadsheetClient, call: Call, input: CreateSpreadsheetInput): Promise<MutationAttempt<SpreadsheetInfo>> {
  const operation = 'createSpreadsheet';
  const empty = emptySpreadsheet();
  if (!validText(input.title, 255, /[\r\n]/)) return mutationBranch(client, operation, 'defect', empty, 'VALIDATION', 'spreadsheet title is invalid');
  const maxSends = call.maxSendsOverride ?? definitionMaxSends(CreateSpreadsheetDefinition);
  let fence: Fence;
  try { fence = newFence(call, CreateSpreadsheetDefinition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
  catch { return mutationBranch(client, operation, 'defect', empty, 'LOCAL_DEFECT', 'spreadsheet create checkpoint could not be initialized'); }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return mutationRetry(client, operation, 'TRANSPORT', 'spreadsheet create checkpoint is unavailable');
  const identifier = decision.marker?.providerId;
  if (identifier) {
    const resolved = await client.resolve(call);
    if (resolved.credential && validSpreadsheetId(identifier)) {
      const metadata = await readMetadata(client, call, resolved.credential, identifier);
      if (metadata.info?.spreadsheetId === identifier) return success(client, call, 'created', metadata.info, identifier);
    }
    if (decision.kind !== 'readBackRequired') return mutationRetry(client, operation, 'TRANSPORT', 'created spreadsheet ID requires confirmation');
  }
  if (decision.kind === 'readBackRequired') return uncertain(client, operation, empty, 'spreadsheet creation could not be confirmed before the send cap');
  const resolved = await client.resolve(call);
  const priorSends = decision.priorSendUpperBound ?? 0;
  if (!resolved.credential) return mutationCredentials(resolved, empty, priorSends > 0);
  const credential = resolved.credential;
  return limitedDispatch(client, call, fence, signal => client.createSpreadsheetRequest(call, credential, input.title, signal),
    operation, priorSends, maxSends, empty, 'created', spreadsheetInfo, value => [value.spreadsheetId, value.spreadsheetId]);
}

async function appendRow(client: SpreadsheetClient, call: Call, input: AppendRowInput): Promise<MutationAttempt<RowWriteResult>> {
  const operation = 'appendRow';
  const empty = emptyRow();
  if (!validRow(input.spreadsheetId, input.sheetName, input.values)) {
    return mutationBranch(client, operation, 'defect', empty, 'VALIDATION', 'spreadsheet, tab, or values are invalid');
  }
  const maxSends = call.maxSendsOverride ?? definitionMaxSends(AppendRowDefinition);
  let fence: Fence;
  try { fence = newFence(call, AppendRowDefinition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
  catch { return mutationBranch(client, operation, 'defect', empty, 'LOCAL_DEFECT', 'append checkpoint could not be initialized'); }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return mutationRetry(client, operation, 'TRANSPORT', 'append checkpoint is unavailable');
  const resolved = await client.resolve(call);
  const priorSends = decision.priorSendUpperBound ?? 0;
  if (!resolved.credential) return mutationCredentials(resolved, empty, priorSends > 0);
  const credential = resolved.credential;
  const locator = decision.marker?.providerId;
  if (locator && (decision.kind === 'readBackRequired' || decision.kind === 'readBackThenResendAllowed')) {
    const confirmed = await readAppendedRow(client, call, credential, input, locator);
    if (confirmed) return success(client, call, 'appended', confirmed, `${input.spreadsheetId}#${locator}`);
    if (decision.kind !== 'readBackRequired') return mutationRetry(client, operation, 'TRANSPORT', 'appended row locator requires confirmation');
  }
  if (decision.kind === 'readBackRequired') return uncertain(client, operation, empty, 'append could not be confirmed before the send cap');

  const target = quoteSheet(input.sheetName);
  return limitedDispatch(client, call, fence, signal => client.request(call, credential, 'POST', input.spreadsheetId,
      `/values/${goPathEscape(target)}:append`, { valueInputOption: 'RAW', insertDataOption: 'INSERT_ROWS' },
      rowPayload(target, input.values), false, signal),
    operation, priorSends, maxSends, empty, 'appended', decodeAppendResult,
    row => [row.updatedRange, `${input.spreadsheetId}#${row.updatedRange}`]);
}

async function limitedDispatch<Output>(
  client: SpreadsheetClient, call: Call, fence: Fence, dispatch: (signal: AbortSignal) => Promise<Exchange>,
  operation: string, priorSends: number, maxSends: number, empty: Output, happyBranch: string,
  decode: (exchange: SpreadsheetExchange) => Output | undefined, identifiers: (output: Output) => readonly [string, string],
): Promise<MutationAttempt<Output>> {
  const isFinalSend = priorSends + 1 >= maxSends;
  try {
    const { exchange } = await fence.dispatch(dispatch);
    if (exchange.status === 429 || exchange.status === 503) {
      await fence.recordCanResend();
      return mutationRetry(client, operation, exchange.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'Google temporarily refused the write');
    }
    if (operation === 'createSpreadsheet' && exchange.isProvablyNotSent && !exchange.status) {
      await fence.recordCanResend();
      return mutationRetry(client, operation, 'TRANSPORT', 'Google write request was not sent');
    }
    if (exchange.error || exchange.isTooLarge) return unknownWrite(client, operation, empty, isFinalSend, 'Google write outcome is unknown');
    if (exchange.status !== 200) {
      if (priorSends || !isDefiniteRefusal(exchange)) return unknownWrite(client, operation, empty, isFinalSend, 'Google write outcome is unknown');
      await fence.recordCanResend();
      if (operation === 'appendRow' && exchange.status === 404) {
        return mutationBranch(client, operation, 'notFound', empty, 'NOT_FOUND', 'spreadsheet or tab was not found');
      }
      return mutationBranch(client, operation, 'providerRejected', empty, 'PROVIDER_REJECTION', `Google rejected HTTP ${exchange.status}`);
    }
    const output = decode(exchange);
    if (output === undefined) return unknownWrite(client, operation, empty, isFinalSend, 'Google accepted the write but returned invalid metadata');
    const [markerId, objectId] = identifiers(output);
    try { await fence.recordProviderId(markerId); }
    catch { /* Google already confirmed the write. */ }
    return success(client, call, happyBranch, output, objectId);
  } catch { return mutationRetry(client, operation, 'AVAILABILITY', 'Google write checkpoint is unavailable'); }
}

async function readAppendedRow(
  client: SpreadsheetClient, call: Call, credential: Credentials, input: AppendRowInput, locator: string,
): Promise<RowWriteResult | undefined> {
  const rowNumber = firstRowNumber(locator);
  if (!rowNumber) return undefined;
  const { exchange } = await client.request(call, credential, 'GET', input.spreadsheetId, `/values/${goPathEscape(locator)}`, {});
  if (exchange.status !== 200 || exchange.error || exchange.isTooLarge) return undefined;
  const cells = client.decodeValues(exchange, 'appendRow').value?.values;
  const row = cells?.[0];
  if (cells?.length !== 1 || !row || row.length !== input.values?.length || !row.every((value, index) => value === input.values?.[index])) return undefined;
  return { rowNumber, updatedRange: locator };
}

async function deleteSpreadsheet(client: SpreadsheetClient, call: Call, input: DeleteSpreadsheetInput): Promise<MutationAttempt<DeletedSpreadsheet>> {
  const operation = 'deleteSpreadsheet';
  const empty = { spreadsheetId: '' };
  if (!validSpreadsheetId(input.spreadsheetId)) return mutationBranch(client, operation, 'defect', empty, 'VALIDATION', 'spreadsheet ID is invalid');
  const resolved = await client.resolve(call);
  if (!resolved.credential) return mutationCredentials(resolved, empty);
  const { exchange } = await client.deleteSpreadsheetRequest(call, resolved.credential, input.spreadsheetId);
  const kind = retryStatus(exchange);
  if (kind) return mutationRetry(client, operation, kind, 'Drive deletion outcome is unknown');
  if (exchange.status === 200 || exchange.status === 204 || exchange.status === 404 && isDefiniteRefusal(exchange)) {
    return success(client, call, 'deleted', { spreadsheetId: input.spreadsheetId }, input.spreadsheetId);
  }
  return safeRefusal(client, operation, empty, exchange, false);
}

async function createSheet(client: SpreadsheetClient, call: Call, input: CreateSheetInput): Promise<MutationAttempt<SpreadsheetTab>> {
  const operation = 'createSheet';
  const empty = emptyTab();
  const { spreadsheetId, title } = input;
  if (!validSpreadsheetId(spreadsheetId) || !validSheetTitle(title)) {
    return mutationBranch(client, operation, 'defect', empty, 'VALIDATION', 'spreadsheet ID or tab title is invalid');
  }
  const resolved = await client.resolve(call);
  if (!resolved.credential) return mutationCredentials(resolved, empty);
  const sheetId = createHash('sha256').update(call.id).digest().readUInt32BE(0) & maxSheetId;
  const objectId = `${spreadsheetId}#${sheetId}`;
  const body = { requests: [{ addSheet: { properties: { sheetId, title } } }] };
  const { exchange, credential } = await client.request(call, resolved.credential, 'POST', spreadsheetId, ':batchUpdate', {}, body);
  const kind = retryStatus(exchange);
  if (kind) return mutationRetry(client, operation, kind, 'tab creation outcome is unknown');
  if (exchange.status === 400 || exchange.status === 409) {
    const metadata = await readMetadata(client, call, credential, spreadsheetId);
    if (metadata.kind) return mutationRetry(client, operation, metadata.kind, 'Google tab read-back is unavailable');
    const confirmed = metadata.info?.sheets?.find(tab => tab.sheetId === sheetId && tab.title === title);
    if (confirmed) return success(client, call, 'created', confirmed, objectId);
  }
  if (exchange.status !== 200) return safeRefusal(client, operation, empty, exchange);
  const replies = responseObject(exchange).replies;
  const tab = Array.isArray(replies) && replies.length === 1
    ? decodeTab(field(field(replies[0], 'addSheet'), 'properties')) : undefined;
  if (!tab || tab.sheetId !== sheetId || tab.title !== title) return mutationRetry(client, operation, 'PROTOCOL', 'Google returned invalid created tab metadata');
  return success(client, call, 'created', tab, objectId);
}

async function deleteSheet(client: SpreadsheetClient, call: Call, input: DeleteSheetInput): Promise<MutationAttempt<DeletedSheet>> {
  const operation = 'deleteSheet';
  const empty = { spreadsheetId: '', sheetId: 0 };
  const { spreadsheetId, sheetId } = input;
  if (!validSpreadsheetId(spreadsheetId) || !Number.isSafeInteger(sheetId) || sheetId < 0 || sheetId > maxSheetId) {
    return mutationBranch(client, operation, 'defect', empty, 'VALIDATION', 'spreadsheet or tab ID is invalid');
  }
  const resolved = await client.resolve(call);
  if (!resolved.credential) return mutationCredentials(resolved, empty);
  const objectId = `${spreadsheetId}#${sheetId}`;
  const body = { requests: [{ deleteSheet: { sheetId } }] };
  const { exchange, credential } = await client.request(call, resolved.credential, 'POST', spreadsheetId, ':batchUpdate', {}, body);
  const kind = retryStatus(exchange);
  if (kind) return mutationRetry(client, operation, kind, 'tab deletion outcome is unknown');
  if (exchange.status === 400) {
    const metadata = await readMetadata(client, call, credential, spreadsheetId);
    if (metadata.kind) return mutationRetry(client, operation, metadata.kind, 'Google tab read-back is unavailable');
    if (metadata.info) {
      if (metadata.info.sheets?.some(tab => tab.sheetId === sheetId)) {
        return mutationBranch(client, operation, 'providerRejected', empty, 'PROVIDER_REJECTION', 'Google rejected tab deletion');
      }
      return success(client, call, 'deleted', { spreadsheetId, sheetId }, objectId);
    }
  }
  if (exchange.status !== 200) return safeRefusal(client, operation, empty, exchange);
  return success(client, call, 'deleted', { spreadsheetId, sheetId }, objectId);
}

async function clearValues(client: SpreadsheetClient, call: Call, input: ClearValuesInput): Promise<MutationAttempt<ClearedValues>> {
  const operation = 'clearValues';
  const empty = { spreadsheetId: '', clearedRange: '' };
  if (!validSpreadsheetId(input.spreadsheetId) || !validText(input.range, 512, /[\r\n]/)) {
    return mutationBranch(client, operation, 'defect', empty, 'VALIDATION', 'spreadsheet ID or range is invalid');
  }
  const resolved = await client.resolve(call);
  if (!resolved.credential) return mutationCredentials(resolved, empty);
  const { exchange } = await client.request(call, resolved.credential, 'POST', input.spreadsheetId, `/values/${goPathEscape(input.range)}:clear`, {}, {});
  const kind = retryStatus(exchange);
  if (kind) return mutationRetry(client, operation, kind, 'range clear outcome is unknown');
  if (exchange.status !== 200) return safeRefusal(client, operation, empty, exchange);
  const document = responseObject(exchange);
  if (document.spreadsheetId !== input.spreadsheetId || typeof document.clearedRange !== 'string' || !document.clearedRange) {
    return mutationRetry(client, operation, 'PROTOCOL', 'Google returned invalid clear metadata');
  }
  return success(client, call, 'cleared', { spreadsheetId: input.spreadsheetId, clearedRange: document.clearedRange }, input.spreadsheetId);
}

async function updateRow(client: SpreadsheetClient, call: Call, input: UpdateRowInput): Promise<MutationAttempt<RowWriteResult>> {
  const operation = 'updateRow';
  const empty = emptyRow();
  const { spreadsheetId, sheetName, rowNumber, values } = input;
  if (!validRow(spreadsheetId, sheetName, values) || !Number.isSafeInteger(rowNumber) || rowNumber < 1) {
    return mutationBranch(client, operation, 'defect', empty, 'VALIDATION', 'spreadsheet, tab, row, or values are invalid');
  }
  const resolved = await client.resolve(call);
  if (!resolved.credential) return mutationCredentials(resolved, empty);
  const target = `${quoteSheet(sheetName)}!A${rowNumber}`;
  const { exchange } = await client.request(call, resolved.credential, 'PUT', spreadsheetId, `/values/${goPathEscape(target)}`,
    { valueInputOption: 'RAW' }, rowPayload(target, values));
  const kind = retryStatus(exchange);
  if (kind) return mutationRetry(client, operation, kind, 'row update outcome is unknown');
  if (exchange.status !== 200) return safeRefusal(client, operation, empty, exchange);
  const updatedRange = responseObject(exchange).updatedRange;
  if (typeof updatedRange !== 'string' || !updatedRange.trim()) return mutationRetry(client, operation, 'PROTOCOL', 'row update response is invalid');
  return success(client, call, 'updated', { rowNumber, updatedRange }, `${spreadsheetId}#${updatedRange}`);
}

async function readMetadata(
  client: SpreadsheetClient, call: Call, credential: Credentials, identifier: string,
): Promise<{ info?: SpreadsheetInfo; kind?: Failure['kind'] }> {
  const { exchange } = await client.request(call, credential, 'GET', identifier, '', {});
  const kind = retryStatus(exchange);
  if (kind) return { kind };
  if (exchange.status !== 200) return {};
  const info = spreadsheetInfo(exchange);
  return info ? { info } : { kind: 'PROTOCOL' };
}

function retryStatus(exchange: SpreadsheetExchange): Failure['kind'] | undefined {
  if (exchange.error || exchange.isTooLarge || !exchange.status) return 'TRANSPORT';
  if (exchange.status === 429) return 'RATE_LIMIT';
  if (exchange.status === 408 || exchange.status >= 500) return 'AVAILABILITY';
  return undefined;
}

function safeRefusal<Output>(
  client: SpreadsheetClient, operation: string, empty: Output, exchange: SpreadsheetExchange, allowsNotFound = true,
): MutationAttempt<Output> {
  if (!isDefiniteRefusal(exchange)) return mutationRetry(client, operation, 'AVAILABILITY', 'Google write outcome is unknown');
  if (allowsNotFound && exchange.status === 404) {
    return mutationBranch(client, operation, 'notFound', empty, 'NOT_FOUND', 'spreadsheet, tab, or range was not found');
  }
  return mutationBranch(client, operation, 'providerRejected', empty, 'PROVIDER_REJECTION', `Google rejected HTTP ${exchange.status}`);
}

function isDefiniteRefusal(exchange: SpreadsheetExchange): boolean {
  if (!refusalStatuses.has(exchange.status)) return false;
  const value = responseObject(exchange);
  return Object.keys(value).length === 1 && field(value.error, 'code') === exchange.status;
}

function queryBranch<Output>(client: SpreadsheetClient, operation: string, branch: string, output: Output, kind: Failure['kind'], message: string): QueryAttempt<Output> {
  return newQueryBranch(branch, output, {}, client.failure(operation, kind, message));
}

function mutationBranch<Output>(client: SpreadsheetClient, operation: string, branch: string, output: Output, kind: Failure['kind'], message: string): MutationAttempt<Output> {
  return newMutationBranch(branch, output, {}, client.failure(operation, kind, message));
}

function mutationCredentials<Output>(
  resolved: { reauthorization: boolean; failure?: Failure }, empty: Output, hasPriorSend = false,
): MutationAttempt<Output> {
  return resolved.reauthorization && !hasPriorSend
    ? newMutationBranch('defect', empty, {}, resolved.failure)
    : newMutationRetry(resolved.failure!);
}

function mutationRetry<Output>(client: SpreadsheetClient, operation: string, kind: Failure['kind'], message: string): MutationAttempt<Output> {
  return newMutationRetry(client.failure(operation, kind, message));
}

function uncertain<Output>(client: SpreadsheetClient, operation: string, empty: Output, message: string): MutationAttempt<Output> {
  return newMutationUncertain(empty, client.failure(operation, 'AVAILABILITY', message));
}

function unknownWrite<Output>(client: SpreadsheetClient, operation: string, empty: Output, isFinalSend: boolean, message: string): MutationAttempt<Output> {
  return isFinalSend ? uncertain(client, operation, empty, message) : mutationRetry(client, operation, 'AVAILABILITY', message);
}

function success<Output>(client: SpreadsheetClient, call: Call, branch: string, output: Output, providerObjectId: string): MutationAttempt<Output> {
  return newMutationBranch(branch, output, { callId: call.id, provider: 'google-sheets', observedAt: client.now().toISOString(), providerObjectId });
}

function responseObject(exchange: SpreadsheetExchange): Record<string, unknown> {
  try {
    const value: unknown = JSON.parse(Buffer.from(exchange.body).toString());
    return isObject(value) ? value : {};
  } catch { return {}; }
}

function isObject(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function field(value: unknown, name: string): unknown {
  return isObject(value) ? value[name] : undefined;
}

function validText(value: unknown, maximum: number, forbidden: RegExp): value is string {
  if (typeof value !== 'string' || !value.trim() || forbidden.test(value)) return false;
  const bytes = Buffer.from(value);
  return bytes.length <= maximum && bytes.toString() === value;
}

function validSpreadsheetId(value: unknown): value is string {
  return validText(value, 256, /[/\\?&#\r\n ]/) && Buffer.byteLength(value) >= 3;
}

function validSheetTitle(title: string): boolean {
  return validText(title, 100, /[[\]:*?/\\\r\n]/) && !title.startsWith("'") && !title.endsWith("'");
}

function validRow(spreadsheetId: string, sheetName: string, values: unknown): values is string[] {
  return validSpreadsheetId(spreadsheetId) && validSheetTitle(sheetName) &&
    Array.isArray(values) && values.length > 0 && values.length <= 1000 && values.every(value => typeof value === 'string');
}

function rowPayload(range: string, values: string[] | null) {
  return { range, majorDimension: 'ROWS', values: [values] };
}

function decodeTab(value: unknown): SpreadsheetTab | undefined {
  if (!isObject(value)) return undefined;
  const sheetId = value.sheetId ?? 0;
  if (typeof sheetId !== 'number' || !Number.isSafeInteger(sheetId) || sheetId < 0 || typeof value.title !== 'string' || !value.title) return undefined;
  return { sheetId, title: value.title };
}

function spreadsheetInfo(exchange: SpreadsheetExchange): SpreadsheetInfo | undefined {
  const document = responseObject(exchange);
  const title = field(document.properties, 'title');
  if (!validSpreadsheetId(document.spreadsheetId) || typeof title !== 'string' || !title) return undefined;
  const entries = document.sheets ?? [];
  if (!Array.isArray(entries)) return undefined;
  const sheets: SpreadsheetTab[] = [];
  for (const entry of entries) {
    const tab = decodeTab(field(entry, 'properties'));
    if (!tab) return undefined;
    sheets.push(tab);
  }
  return { spreadsheetId: document.spreadsheetId, title, ...(sheets.length ? { sheets } : {}) };
}

function decodeAppendResult(exchange: SpreadsheetExchange): RowWriteResult | undefined {
  const locator = field(responseObject(exchange).updates, 'updatedRange');
  if (typeof locator !== 'string') return undefined;
  const rowNumber = firstRowNumber(locator);
  return rowNumber ? { rowNumber, updatedRange: locator } : undefined;
}
