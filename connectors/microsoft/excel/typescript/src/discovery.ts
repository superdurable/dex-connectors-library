// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type Query, type QueryAttempt, type ReceiptDraft,
} from '@superdurable/connectors-sdk';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import {
  CreateWorksheetBranch, CreateWorksheetDefinition, FindTableRowDefinition, ListTableColumnsDefinition,
  ListWorkbooksDefinition, ListWorksheetsDefinition,
} from './generated/definitions.js';
import type {
  CreateWorksheetInput, CreateWorksheetOutput, Credentials, FindTableRowInput, FindTableRowOutput,
  ListTableColumnsInput, ListTableColumnsOutput, ListWorkbooksInput, ListWorkbooksOutput,
  ListWorksheetsInput, ListWorksheetsOutput, WorkbookItem, Worksheet,
} from './generated/models.js';
import {
  decodeColumns, decodeRange, graphID, MissingValuesError, validateTableLocation, validateWorkbook,
  validateWorksheet, worksheetID, wireCell,
} from './excel_values.js';
import {
  classifyGraphError, errorTokens, excelFailure, graphJSON, pathEscape, statusFailureKind, tablePath,
  workbookPath, type GraphClient, type GraphResult, type ReadFailure,
} from './graph.js';

const sheetFields = '?$select=id,name,position,visibility';
const workbookSearch = "/root/search(q='.xlsx')";
const readBranches = { NotFound: 'notFound', TooLarge: 'tooLarge', ProviderRejected: 'providerRejected', InvalidResponse: 'invalidResponse' };
const emptySheet = (): CreateWorksheetOutput => ({ worksheet: { id: '', name: '', position: 0, visibility: '' } });

/** List the ordered column IDs, positions, and names of one table. */
export class ListTableColumnsOperation implements Query<ListTableColumnsInput, ListTableColumnsOutput> {
  /** Bind the Graph client. */ constructor(private readonly graph: GraphClient) { if (!graph) throw new TypeError('Graph client is required'); }
  /** Return the generated list contract. */ definition() { return ListTableColumnsDefinition; }
  /** Read and validate a table's column definitions. */
  async invoke(call: Call, input: ListTableColumnsInput): Promise<QueryAttempt<ListTableColumnsOutput>> {
    const operation = 'listTableColumns';
    const zero = { columns: [] };
    try { validateTableLocation(input); }
    catch { return queryBranch(operation, 'defect', zero, 'VALIDATION', 'table location is invalid'); }
    const target = tablePath(input.driveId, input.workbookId, input.table);
    const read = await readGraph(this.graph, call, operation, target + '/columns?$select=id,index,name', zero);
    if ('failure' in read) return read.failure;
    try { return newQueryBranch('listed', { columns: decodeColumns(read.result.body) }, read.receipt); }
    catch { return queryBranch(operation, 'invalidResponse', zero, 'PROTOCOL', 'provider returned invalid table columns', read.receipt); }
  }
}

/** Find the first row with an exact typed cell match. */
export class FindTableRowOperation implements Query<FindTableRowInput, FindTableRowOutput> {
  /** Bind the Graph client. */ constructor(private readonly graph: GraphClient) { if (!graph) throw new TypeError('Graph client is required'); }
  /** Return the generated exact-match contract. */ definition() { return FindTableRowDefinition; }
  /** Match the cell's original type and value. */
  async invoke(call: Call, input: FindTableRowInput): Promise<QueryAttempt<FindTableRowOutput>> {
    const operation = 'findTableRow';
    const zero = { row: { index: 0, values: {} } };
    try {
      validateTableLocation(input);
      if (!input.column) throw new TypeError('column is required');
      wireCell(input.value);
    } catch { return queryBranch(operation, 'defect', zero, 'VALIDATION', 'table, column, and value are required'); }
    const target = tablePath(input.driveId, input.workbookId, input.table);
    const columnsRead = await readGraph(this.graph, call, operation, target + '/columns?$select=id,index,name', zero);
    if ('failure' in columnsRead) return columnsRead.failure;
    let columns: string[];
    try { columns = decodeColumns(columnsRead.result.body).map(column => column.name); }
    catch { return queryBranch(operation, 'invalidResponse', zero, 'PROTOCOL', 'provider returned invalid table columns', columnsRead.receipt); }
    const index = columns.indexOf(input.column);
    if (index < 0) return queryBranch(operation, 'defect', zero, 'VALIDATION', 'table has no column with that name');
    const data = await readGraph(this.graph, call, operation, target + '/dataBodyRange?$select=address,rowCount,columnCount,values', zero, columnsRead.result.credentials);
    if ('failure' in data) return data.failure;
    try {
      const range = decodeRange(data.result.body, false);
      if (range.rowCount * range.columnCount > this.graph.maxCells) throw new MissingValuesError();
      if (range.columnCount !== columns.length) throw new TypeError('table column count changed');
      const rowIndex = range.values.findIndex(row => row[index] === input.value);
      const row = range.values[rowIndex];
      if (row) return newQueryBranch('found', { row: {
        index: rowIndex, values: Object.fromEntries(columns.map((name, columnIndex) => [name, row[columnIndex] ?? null])),
      } }, data.receipt);
    } catch (error) {
      if (error instanceof MissingValuesError)
        return queryBranch(operation, 'tooLarge', zero, 'RESPONSE_TOO_LARGE', 'table exceeds the configured cell limit', data.receipt);
      return queryBranch(operation, 'invalidResponse', zero, 'PROTOCOL', 'provider returned invalid table rows', data.receipt);
    }
    return queryBranch(operation, 'notFound', zero, 'NOT_FOUND', 'table has no row with that column value', data.receipt);
  }
}

/** List the worksheet identities of one workbook. */
export class ListWorksheetsOperation implements Query<ListWorksheetsInput, ListWorksheetsOutput> {
  /** Bind the Graph client. */ constructor(private readonly graph: GraphClient) { if (!graph) throw new TypeError('Graph client is required'); }
  /** Return the generated worksheet list contract. */ definition() { return ListWorksheetsDefinition; }
  /** Read the complete worksheet list. */
  async invoke(call: Call, input: ListWorksheetsInput): Promise<QueryAttempt<ListWorksheetsOutput>> {
    const operation = 'listWorksheets';
    const zero = { worksheets: [] };
    try { validateWorkbook(input.driveId, input.workbookId); }
    catch { return queryBranch(operation, 'defect', zero, 'VALIDATION', 'workbook location is invalid'); }
    const target = workbookPath(input.driveId, input.workbookId) + '/worksheets' + sheetFields;
    const read = await readGraph(this.graph, call, operation, target, zero);
    if ('failure' in read) return read.failure;
    try {
      const document = object(graphJSON(read.result.body));
      if (text(document['@odata.nextLink'])) throw new TypeError('worksheet list is incomplete');
      const worksheets = records(document).map(worksheet);
      for (const sheet of worksheets) {
        validateWorksheet(sheet.name);
        if (!sheet.id || sheet.position < 0) throw new TypeError('invalid worksheet identity');
      }
      return newQueryBranch('listed', { worksheets }, read.receipt);
    } catch {
      return queryBranch(operation, 'invalidResponse', zero, 'PROTOCOL', 'provider returned an invalid worksheet list', read.receipt);
    }
  }
}

/** Search one drive for Excel workbooks and return a continuation token. */
export class ListWorkbooksOperation implements Query<ListWorkbooksInput, ListWorkbooksOutput> {
  /** Bind the Graph client. */ constructor(private readonly graph: GraphClient) { if (!graph) throw new TypeError('Graph client is required'); }
  /** Return the generated workbook list contract. */ definition() { return ListWorkbooksDefinition; }
  /** Request one search page and validate the returned continuation. */
  async invoke(call: Call, input: ListWorkbooksInput): Promise<QueryAttempt<ListWorkbooksOutput>> {
    const operation = 'listWorkbooks';
    const zero = { workbooks: [] };
    const { driveId, pageToken = '' } = input;
    if (!graphID.test(driveId) || Buffer.byteLength(pageToken) > 4096 || /\p{Cc}/u.test(pageToken) ||
        Buffer.from(pageToken).toString() !== pageToken)
      return queryBranch(operation, 'defect', zero, 'VALIDATION', 'drive ID or page token is invalid');
    const suffix = pageToken ? '&' + new URLSearchParams({ '$skiptoken': pageToken }) : '';
    const path = '/drives/' + pathEscape(driveId) + workbookSearch + '?$select=id,name,file,parentReference' + suffix;
    const read = await readGraph(this.graph, call, operation, path, zero);
    if ('failure' in read) return read.failure;
    try { return newQueryBranch('listed', workbooks(read.result.body, driveId), read.receipt); }
    catch { return queryBranch(operation, 'invalidResponse', zero, 'PROTOCOL', 'provider returned an invalid workbook page', read.receipt); }
  }
}

/** Create a named sheet after a preflight lookup and durable send checkpoint. */
export class CreateWorksheetOperation implements Mutation<CreateWorksheetInput, CreateWorksheetOutput> {
  /** Bind the Graph client. */ constructor(private readonly graph: GraphClient) { if (!graph) throw new TypeError('Graph client is required'); }
  /** Return the generated creation contract. */ definition() { return CreateWorksheetDefinition; }
  /** Keep the same checkpoint identity across retries. */ idempotencyKey(callId: string): string { return callId; }
  /** Check the name before each permitted send. */
  async invoke(call: Call, input: CreateWorksheetInput): Promise<MutationAttempt<CreateWorksheetOutput>> {
    const operation = 'createWorksheet';
    try {
      validateWorkbook(input.driveId, input.workbookId);
      validateWorksheet(input.name);
      if (worksheetID.test(input.name) || Buffer.from(input.name).toString() !== input.name)
        throw new TypeError('invalid worksheet name');
    } catch { return sheetBranch('defect', 'VALIDATION', 'workbook or worksheet name is invalid'); }
    let fence: Fence;
    const maxSends = call.maxSendsOverride ?? definitionMaxSends(CreateWorksheetDefinition);
    try { fence = newFence(call, CreateWorksheetDefinition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
    catch { return sheetBranch('defect', 'LOCAL_DEFECT', 'worksheet dispatch checkpoint is invalid'); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return sheetRetry('LOCAL_DEFECT', 'worksheet dispatch checkpoint could not be read');
    const prior = decision.priorSendUpperBound ?? 0;
    let credentials: Credentials;
    try { credentials = await this.graph.credentials(call); }
    catch {
      return prior ? sheetRetry('AUTHENTICATION', 'connection credentials are unavailable') :
        sheetBranch('defect', 'AUTHENTICATION', 'connection credentials are unavailable');
    }
    const base = workbookPath(input.driveId, input.workbookId) + '/worksheets';
    const read = await this.graph.request(call, credentials, 'GET', base + '/' + pathEscape(input.name) + sheetFields);
    const readFailure = this.graph.readFailure(call, operation, read, { ...CreateWorksheetBranch, NotFound: 'notFound' });
    if (readFailure && readFailure.branch !== 'notFound') {
      if (prior || !readFailure.branch)
        return newMutationRetry(readFailure.failure, prior ? 0 : readFailure.retryAfterMs);
      return newMutationBranch(readFailure.branch, emptySheet(), readFailure.receipt, readFailure.failure);
    }
    if (!readFailure) {
      try { namedSheet(read.body, input.name); }
      catch {
        return prior ? sheetRetry('PROTOCOL', 'provider returned invalid worksheet metadata') :
          sheetBranch('invalidResponse', 'PROTOCOL', 'provider returned invalid worksheet metadata', this.graph.receipt(call, read));
      }
      if (!prior) return sheetBranch('nameConflict', 'CONFLICT', 'worksheet name already exists');
    }
    if (decision.kind === 'readBackRequired')
      return newMutationUncertain(emptySheet(), excelFailure(operation, 'TRANSPORT', 'worksheet creation could not be confirmed after the send cap'));
    const send = this.graph.request.bind(this.graph, call, read.credentials, 'POST', base + '/add', { name: input.name });
    let result: GraphResult;
    try { result = await fence.dispatch(send); }
    catch (error) {
      if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError ||
          error instanceof AggregateError && error.errors.some(cause => cause instanceof InsufficientTimeError))
        return sheetRetry('TRANSPORT', 'worksheet send outcome is unknown');
      throw error;
    }
    return this.classifyWrite(call, input.name, result, fence, prior);
  }

  private async classifyWrite(call: Call, name: string, result: GraphResult, fence: Fence, prior: number): Promise<MutationAttempt<CreateWorksheetOutput>> {
    if (result.transportFailure) return sheetRetry('TRANSPORT', 'worksheet send outcome is unknown');
    const received = this.graph.receipt(call, result);
    if (result.status === 201) {
      try {
        if (result.tooLarge) throw new TypeError('oversized worksheet metadata');
        return newMutationBranch('created', { worksheet: namedSheet(result.body, name) }, received);
      } catch { return sheetRetry('PROTOCOL', 'worksheet response is invalid'); }
    }
    const tokens = errorTokens(result.body);
    const kind = statusFailureKind(result.status, tokens);
    const knownRejection = result.status === 429 || result.status === 503;
    if (!knownRejection && (prior || classifyGraphError(result.status, tokens) === 'retry' || !tokens.length ||
        ![400, 401, 403, 404, 411, 413, 414, 415, 422].includes(result.status)))
      return sheetRetry(kind, 'worksheet creation outcome is unknown');
    try { await fence.recordCanResend(); }
    catch (error) {
      if (!(error instanceof CheckpointError)) throw error;
      return sheetRetry('AVAILABILITY', 'worksheet rejection checkpoint could not be recorded');
    }
    return knownRejection ?
      sheetRetry(kind, 'provider temporarily rejected worksheet creation', this.graph.retryAfter(result.headers)) :
      sheetBranch('providerRejected', kind, 'provider rejected worksheet creation', received);
  }
}

async function readGraph<Output>(
  graph: GraphClient, call: Call, operation: string, path: string, zero: Output, credentials?: Credentials,
): Promise<{ result: GraphResult; receipt: ReceiptDraft } | { failure: QueryAttempt<Output> }> {
  let resolved: Credentials;
  try { resolved = credentials ?? await graph.credentials(call); }
  catch { return { failure: queryBranch(operation, 'defect', zero, 'AUTHENTICATION', 'connection credentials are unavailable') }; }
  const result = await graph.request(call, resolved, 'GET', path);
  const failure = graph.readFailure(call, operation, result, readBranches);
  return failure ? { failure: fromReadFailure(failure, zero) } : { result, receipt: graph.receipt(call, result) };
}
function fromReadFailure<Output>(read: ReadFailure, zero: Output): QueryAttempt<Output> {
  return read.branch ? newQueryBranch(read.branch, zero, read.receipt, read.failure) : newQueryRetry(read.failure, read.retryAfterMs);
}
function queryBranch<Output>(operation: string, branch: string, zero: Output, kind: Failure['kind'], message: string, receipt: ReceiptDraft = {}): QueryAttempt<Output> {
  return newQueryBranch(branch, zero, receipt, excelFailure(operation, kind, message));
}
function sheetBranch(branch: string, kind: Failure['kind'], message: string, receipt: ReceiptDraft = {}): MutationAttempt<CreateWorksheetOutput> {
  return newMutationBranch(branch, emptySheet(), receipt, excelFailure('createWorksheet', kind, message));
}
function sheetRetry(kind: Failure['kind'], message: string, delay = 0): MutationAttempt<CreateWorksheetOutput> {
  return newMutationRetry(excelFailure('createWorksheet', kind, message), delay);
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
function records(document: Record<string, unknown>): unknown[] {
  if (!Array.isArray(document.value)) throw new TypeError('provider list is missing');
  return document.value;
}
function worksheet(value: unknown): Worksheet {
  const wire = object(value);
  const position = wire.position ?? 0;
  if (typeof position !== 'number' || !Number.isSafeInteger(position)) throw new TypeError('worksheet position is invalid');
  return { id: text(wire.id), name: text(wire.name), position, visibility: text(wire.visibility) };
}
function namedSheet(body: Uint8Array, name: string): Worksheet {
  const sheet = worksheet(graphJSON(body));
  if (!sheet.id || sheet.name !== name) throw new TypeError('worksheet identity is invalid');
  return sheet;
}
function workbooks(body: Uint8Array, driveId: string): ListWorkbooksOutput {
  const document = object(graphJSON(body));
  const items: WorkbookItem[] = [];
  for (const record of records(document)) {
    const wire = object(record);
    const id = text(wire.id), name = text(wire.name);
    if (!graphID.test(id) || !name || text(object(wire.parentReference).driveId) !== driveId)
      throw new TypeError('invalid workbook identity');
    if (wire.file != null && name.toLowerCase().endsWith('.xlsx')) items.push({ id, name, driveId });
  }
  const link = text(document['@odata.nextLink']);
  if (!link) return { workbooks: items };
  const target = new URL(link);
  const token = target.searchParams.get('$skiptoken');
  if (target.protocol !== 'https:' || target.host !== 'graph.microsoft.com' || target.username || target.password ||
      decodeURIComponent(target.pathname) !== '/v1.0/drives/' + driveId + workbookSearch || !token)
    throw new TypeError('invalid workbook continuation');
  return { workbooks: items, nextPageToken: token };
}
