// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, newQueryRetry, type Call, type Failure, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { z } from 'zod';
import type { BigQueryClient, BigQueryExchange } from './client.js';
import {
  GetDatasetDefinition,
  ListTablesDefinition,
  GetTableDefinition,
  ListTableRowsDefinition,
  RunReadQueryDefinition,
  GetQueryResultsDefinition,
} from './generated/definitions.js';
import type {
  BigQueryRow,
  Dataset,
  GetDatasetInput,
  GetQueryResultsInput,
  GetTableInput,
  ListTableRowsInput,
  ListTablesInput,
  QueryResultsPage,
  RunReadQueryInput,
  Table,
  TableRowsPage,
  TablesPage,
} from './generated/models.js';

const emptyDataset = (): Dataset => ({ id: '', projectId: '', friendlyName: '' });
const emptyTable = (): Table => ({ id: '', datasetId: '', projectId: '', type: '' });
const emptyTables = (): TablesPage => ({ tables: [] });
const emptyRows = (): TableRowsPage => ({ rows: [] });
const emptyResults = (): QueryResultsPage => ({ jobId: '', rows: [] });
const projectID = /^[A-Za-z0-9][A-Za-z0-9:._~-]{0,255}$/;
const resourceID = /^[A-Za-z0-9_]+$/;
const locationName = /^[A-Za-z0-9_-]{1,64}$/;


/** Read one dataset by project and dataset ID. */
export class GetDatasetOperation implements Query<GetDatasetInput, Dataset> {
  /** Bind the provider client. */ constructor(private readonly client: BigQueryClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetDatasetDefinition; }
  /** Validate inputs and project the bounded provider reply. */
  async invoke(call: Call, input: GetDatasetInput): Promise<QueryAttempt<Dataset>> {
    const operation = 'getDataset';
    const empty = emptyDataset();
    if (!validDataset(input)) return defect(operation, empty, 'dataset identity is invalid');
    const response = await this.client.get(call, datasetPath(input));
    return read(operation, empty, response, body => found(dataset(body, input)));
  }
}


/** Read one page of table identities from a dataset. */
export class ListTablesOperation implements Query<ListTablesInput, TablesPage> {
  /** Bind the provider client. */ constructor(private readonly client: BigQueryClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return ListTablesDefinition; }
  /** Validate inputs and project the bounded provider reply. */
  async invoke(call: Call, input: ListTablesInput): Promise<QueryAttempt<TablesPage>> {
    const operation = 'listTables';
    const empty = emptyTables();
    if (!validDataset(input) || !validPage(input.maxResults, input.pageToken))
      return defect(operation, empty, 'dataset or page input is invalid');
    const limit = input.maxResults || 100;
    const response = await this.client.get(call, pagePath(datasetPath(input) + '/tables', limit, input.pageToken));
    return read(operation, empty, response, body => listed(tables(body, input, limit)));
  }
}


/** Read one table and its top-level schema. */
export class GetTableOperation implements Query<GetTableInput, Table> {
  /** Bind the provider client. */ constructor(private readonly client: BigQueryClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetTableDefinition; }
  /** Validate inputs and project the bounded provider reply. */
  async invoke(call: Call, input: GetTableInput): Promise<QueryAttempt<Table>> {
    const operation = 'getTable';
    const empty = emptyTable();
    if (!validDataset(input) || !resourceID.test(input.tableId))
      return defect(operation, empty, 'table identity is invalid');
    const response = await this.client.get(call, tablePath(input));
    return read(operation, empty, response, body => found(tableMetadata(body, input)));
  }
}


/** Read one bounded page of table rows. */
export class ListTableRowsOperation implements Query<ListTableRowsInput, TableRowsPage> {
  /** Bind the provider client. */ constructor(private readonly client: BigQueryClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return ListTableRowsDefinition; }
  /** Validate inputs and project the bounded provider reply. */
  async invoke(call: Call, input: ListTableRowsInput): Promise<QueryAttempt<TableRowsPage>> {
    const operation = 'listTableRows';
    const empty = emptyRows();
    if (!validDataset(input) || !resourceID.test(input.tableId) || !validPage(input.maxResults, input.pageToken))
      return defect(operation, empty, 'table or page input is invalid');
    const limit = input.maxResults || 100;
    const response = await this.client.get(call, pagePath(tablePath(input) + '/data', limit, input.pageToken));
    return read(operation, empty, response, body => listed(rows(body, limit)));
  }
}


/** Submit one SELECT statement with a billing ceiling. */
export class RunReadQueryOperation implements Query<RunReadQueryInput, QueryResultsPage> {
  /** Bind the provider client. */ constructor(private readonly client: BigQueryClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return RunReadQueryDefinition; }
  /** Validate inputs and project the bounded provider reply. */
  async invoke(call: Call, input: RunReadQueryInput): Promise<QueryAttempt<QueryResultsPage>> {
    const operation = 'runReadQuery';
    const empty = emptyResults();
    const query = trimGoSpace(input.query);
    if (!projectID.test(input.projectId) || !validStatement(query) ||
      !Number.isSafeInteger(input.maximumBytesBilled) || input.maximumBytesBilled <= 0 ||
      !validPage(input.maxResults) || !validLocation(input.location))
      return defect(operation, empty, 'only one bounded SELECT statement is accepted');
    const limit = input.maxResults || 100;
    const response = await this.client.postQuery(call, projectPath(input.projectId) + '/queries', {
      query, useLegacySql: false, maxResults: limit, maximumBytesBilled: String(input.maximumBytesBilled),
      timeoutMs: 10000, ...(input.location ? { location: input.location } : {}),
    });
    return read(operation, empty, response, body => queryResults(body, '', limit), false);
  }
}


/** Read one result page for a query job. */
export class GetQueryResultsOperation implements Query<GetQueryResultsInput, QueryResultsPage> {
  /** Bind the provider client. */ constructor(private readonly client: BigQueryClient) {}
  /** Return the generated Query contract. */ definition(): QueryDefinition { return GetQueryResultsDefinition; }
  /** Validate inputs and project the bounded provider reply. */
  async invoke(call: Call, input: GetQueryResultsInput): Promise<QueryAttempt<QueryResultsPage>> {
    const operation = 'getQueryResults';
    const empty = emptyResults();
    if (!projectID.test(input.projectId) || !validJob(input.jobId) ||
      !validLocation(input.location) || !validPage(input.maxResults, input.pageToken))
      return defect(operation, empty, 'job or page input is invalid');
    const limit = input.maxResults || 100;
    const path = projectPath(input.projectId) + '/queries/' + pathSegment(input.jobId);
    const response = await this.client.get(call, pagePath(path, limit, input.pageToken, input.location));
    return read(operation, empty, response, body => queryResults(body, input.jobId, limit));
  }
}

type Result<Output> = { branch: string; value: Output };

function found<Output>(value: Output | undefined): Result<Output> | undefined {
  return value === undefined ? undefined : { branch: 'found', value };
}

function listed<Output>(value: Output | undefined): Result<Output> | undefined {
  return value === undefined ? undefined : { branch: 'listed', value };
}

function branch<Output>(
  operation: string, empty: Output, branchId: string, kind: Failure['kind'], message: string,
): QueryAttempt<Output> {
  return newQueryBranch(branchId, empty, {}, { kind, provider: 'google-bigquery', operation, message });
}

function defect<Output>(operation: string, empty: Output, message: string): QueryAttempt<Output> {
  return branch(operation, empty, 'defect', 'VALIDATION', message);
}

function retry<Output>(operation: string, kind: Failure['kind'], message: string, delay = 0): QueryAttempt<Output> {
  return newQueryRetry({ kind, provider: 'google-bigquery', operation, message }, delay);
}

function read<Output>(
  operation: string, empty: Output, response: BigQueryExchange, decode: (body: unknown) => Result<Output> | undefined,
  hasNotFound = true,
): QueryAttempt<Output> {
  if (response.error === 'credential')
    return branch(operation, empty, 'defect', 'AUTHENTICATION', 'connection credentials are unavailable');
  if (response.error === 'tooLarge')
    return branch(operation, empty, 'invalidResponse', 'RESPONSE_TOO_LARGE', 'BigQuery response exceeded the limit');
  if (response.error) return retry(operation, 'TRANSPORT', 'BigQuery request failed');
  if (response.status === 408 || response.status === 429 || response.status >= 500)
    return retry(operation, response.status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', 'BigQuery asked to retry', response.retryAfterMs);
  if (response.status === 404 && hasNotFound)
    return branch(operation, empty, 'notFound', 'NOT_FOUND', 'BigQuery resource was not found');
  if (response.status !== 200)
    return branch(operation, empty, 'providerRejected', 'PROVIDER_REJECTION', `BigQuery rejected HTTP ${response.status}`);
  const result = decode(parseDocument(response.body));
  return result === undefined ?
    branch(operation, empty, 'invalidResponse', 'PROTOCOL', 'BigQuery returned invalid resource JSON') :
    newQueryBranch(result.branch, result.value);
}

function parseDocument(body: Uint8Array): unknown {
  try { return JSON.parse(Buffer.from(body).toString('utf8')) as unknown; }
  catch { return undefined; }
}

function validDataset(input: GetDatasetInput): boolean {
  return projectID.test(input.projectId) && resourceID.test(input.datasetId);
}

function validPage(limit = 0, token = ''): boolean {
  return Number.isInteger(limit) && limit >= 0 && limit <= 100 && Buffer.byteLength(token) <= 4096 && !/[\r\n]/.test(token);
}

function validLocation(location = ''): boolean {
  return !location || locationName.test(location);
}

function validJob(job: string): boolean {
  const length = Buffer.byteLength(job);
  return length > 0 && length <= 1024 && !/[/\r\n]/.test(job) && Buffer.from(job).toString() === job;
}

function trimGoSpace(value: string): string {
  return value.replace(/^[\t-\r \u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+|[\t-\r \u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+$/g, '');
}

function validStatement(query: string): boolean {
  return /^SELECT[ \t\n\f\r]+/i.test(query) && Buffer.byteLength(query) <= 100000 &&
    Buffer.from(query).toString() === query && !/[;\0#]|--|\/\*/.test(query);
}

function pathSegment(value: string): string {
  return encodeURIComponent(value).replace(/[!'()*]/g, character =>
    '%' + character.charCodeAt(0).toString(16).toUpperCase(),
  ).replace(/%(?:3A|40|26|3D|2B|24)/g, encoded => String.fromCharCode(parseInt(encoded.slice(1), 16)));
}

function projectPath(project: string): string { return '/bigquery/v2/projects/' + pathSegment(project); }

function datasetPath(input: GetDatasetInput): string {
  return projectPath(input.projectId) + '/datasets/' + input.datasetId;
}

function tablePath(input: GetTableInput): string { return datasetPath(input) + '/tables/' + input.tableId; }

function pagePath(path: string, limit: number, cursor = '', location = ''): string {
  const query = new URLSearchParams({ maxResults: String(limit) });
  if (cursor) query.set('pageToken', cursor);
  if (location) query.set('location', location);
  query.sort();
  return path + '?' + query.toString();
}

const text = z.string().nullish().transform(value => value ?? '');
const pageToken = text.refine(token => validPage(0, token));
const datasetReference = z.object({ projectId: z.string(), datasetId: z.string() });
const datasetSchema = z.object({ datasetReference, friendlyName: text });
const tableIdentity = z.object({
  tableReference: datasetReference.extend({ tableId: z.string().regex(resourceID) }),
  type: text, friendlyName: text,
});
const field = z.object({ name: z.string().min(1), type: z.string().min(1), mode: text });
const tableSchema = tableIdentity.extend({
  schema: z.object({ fields: z.array(field).max(10000).nullish() }).nullish(),
});
const tablePageSchema = z.object({ tables: z.array(tableIdentity).max(100).nullish(), nextPageToken: pageToken });
const cellSchema = z.object({ v: z.unknown() }).refine(cell => Object.hasOwn(cell, 'v'));
const rowSchema = z.object({ f: z.array(cellSchema).max(1000).nullish() }).nullish();
const rowsSchema = z.object({ rows: z.array(rowSchema).max(100).nullish(), pageToken });
const queryResultSchema = rowsSchema.extend({
  jobReference: z.object({ jobId: text, location: text }).nullish(), jobComplete: z.boolean(), totalRows: text,
});

function sameDataset(reference: GetDatasetInput, input: GetDatasetInput): boolean {
  return reference.projectId === input.projectId && reference.datasetId === input.datasetId;
}

function dataset(body: unknown, input: GetDatasetInput): Dataset | undefined {
  const parsed = datasetSchema.safeParse(body);
  if (!parsed.success || !sameDataset(parsed.data.datasetReference, input)) return undefined;
  return { id: input.datasetId, projectId: input.projectId, friendlyName: parsed.data.friendlyName };
}

function projectTable(item: z.infer<typeof tableIdentity>): Table {
  return {
    id: item.tableReference.tableId, projectId: item.tableReference.projectId,
    datasetId: item.tableReference.datasetId, type: item.type,
    ...(item.friendlyName ? { friendlyName: item.friendlyName } : {}),
  };
}

function tables(body: unknown, input: GetDatasetInput, limit: number): TablesPage | undefined {
  const parsed = tablePageSchema.safeParse(body === null ? {} : body);
  if (!parsed.success) return undefined;
  const entries = parsed.data.tables ?? [];
  if (entries.length > limit || entries.some(item => !sameDataset(item.tableReference, input))) return undefined;
  const nextPageToken = parsed.data.nextPageToken;
  return { tables: entries.map(projectTable), ...(nextPageToken ? { nextPageToken } : {}) };
}

function tableMetadata(body: unknown, input: GetTableInput): Table | undefined {
  const parsed = tableSchema.safeParse(body);
  if (!parsed.success) return undefined;
  const item = parsed.data;
  if (!sameDataset(item.tableReference, input) || item.tableReference.tableId !== input.tableId || !item.type)
    return undefined;
  const fields = item.schema?.fields?.map(({ name, type, mode }) => ({
    name, type, ...(mode ? { mode } : {}),
  }));
  return { ...projectTable(item), ...(fields?.length ? { fields } : {}) };
}

function projectRows(rows: z.infer<typeof rowsSchema>['rows']): BigQueryRow[] {
  return (rows ?? []).map(row => ({ cells: (row?.f ?? []).map(cell => ({ value: cell.v })) }));
}

function rows(body: unknown, limit: number): TableRowsPage | undefined {
  const parsed = rowsSchema.safeParse(body === null ? {} : body);
  if (!parsed.success || (parsed.data.rows?.length ?? 0) > limit) return undefined;
  const nextPageToken = parsed.data.pageToken;
  return { rows: projectRows(parsed.data.rows), ...(nextPageToken ? { nextPageToken } : {}) };
}

function queryResults(body: unknown, requestedID: string, limit: number): Result<QueryResultsPage> | undefined {
  const parsed = queryResultSchema.safeParse(body);
  if (!parsed.success || (parsed.data.rows?.length ?? 0) > limit) return undefined;
  const { jobReference, jobComplete, pageToken, totalRows } = parsed.data;
  const jobId = jobReference?.jobId || requestedID;
  const location = jobReference?.location;
  if (!validJob(jobId)) return undefined;
  return { branch: jobComplete ? 'completed' : 'pending', value: {
    jobId, rows: projectRows(parsed.data.rows), ...(location ? { location } : {}),
    ...(pageToken ? { nextPageToken: pageToken } : {}), ...(totalRows ? { totalRows } : {}),
  } };
}
