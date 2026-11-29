// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { newQueryBranch, newQueryRetry, type Call, type Query, type QueryAttempt } from '@superdurable/connectors-sdk';
import type { CodaClient, CodaExchangeFailure } from './client.js';
import { ListDocsDefinition, GetDocDefinition, ListTablesDefinition, GetTableDefinition, ListColumnsDefinition } from './generated/definitions.js';
import type { ColumnsPage, Doc, DocsPage, GetDocInput, GetTableInput, ListColumnsInput, ListDocsInput, ListTablesInput, Table, TablesPage } from './generated/models.js';

function validID(value: unknown): value is string {
  return typeof value === 'string' && value.length > 0 && !/[^A-Za-z0-9_-]/.test(value);
}

function metadataFields(value: unknown): Record<string, unknown> | undefined {
  if (!value || typeof value !== 'object' || Array.isArray(value)) return undefined;
  return Object.fromEntries(Object.entries(value).map(([key, field]) => [key.toLowerCase(), field]));
}

function identity(value: unknown): Doc | undefined {
  const fields = metadataFields(value);
  if (!fields || typeof fields.id !== 'string' || !fields.id || typeof fields.name !== 'string' || !fields.name) return undefined;
  return { id: fields.id, name: fields.name };
}

function invalidInput<T>(operation: string, empty: T): QueryAttempt<T> {
  return newQueryBranch('defect', empty, {}, { kind: 'VALIDATION', provider: 'coda', operation, message: 'invalid Coda metadata input' });
}

function invalidResponse<T>(operation: string, empty: T): QueryAttempt<T> {
  return newQueryBranch('invalidResponse', empty, {}, { kind: 'PROTOCOL', provider: 'coda', operation, message: 'provider returned incomplete metadata' });
}

function exchangeFailure<T>(outcome: CodaExchangeFailure, empty: T): QueryAttempt<T> {
  return outcome.branch === 'retry' ? newQueryRetry(outcome.failure, outcome.retryAfterMs)
    : newQueryBranch(outcome.branch, empty, {}, outcome.failure);
}

async function getMetadata(client: CodaClient, call: Call, operation: string, path: string): Promise<QueryAttempt<Doc>> {
  const empty: Doc = { id: '', name: '' };
  const result = await client.exchange(call, operation, path, new URLSearchParams(), true);
  if ('outcome' in result) return exchangeFailure(result.outcome, empty);
  const item = identity(JSON.parse(Buffer.from(result.body).toString('utf8')));
  return item ? newQueryBranch('found', item) : invalidResponse(operation, empty);
}

async function listMetadata(client: CodaClient, call: Call, operation: string, path: string, input: ListDocsInput, hasNotFound: boolean): Promise<QueryAttempt<DocsPage>> {
  const empty: DocsPage = { items: [], nextPageToken: '' };
  const limit = input.limit === undefined ? 0 : input.limit;
  const token = input.pageToken === undefined ? '' : input.pageToken;
  if (!Number.isInteger(limit) || limit < 0 || limit > 500 || typeof token !== 'string' || Buffer.byteLength(token) > 2048) return invalidInput(operation, empty);
  const query = new URLSearchParams();
  if (limit) query.set('limit', String(limit));
  if (token) query.set('pageToken', token);
  const result = await client.exchange(call, operation, path, query, hasNotFound);
  if ('outcome' in result) return exchangeFailure(result.outcome, empty);
  const fields = metadataFields(JSON.parse(Buffer.from(result.body).toString('utf8')));
  if (!fields || !Array.isArray(fields.items)) return invalidResponse(operation, empty);
  const nextPageToken = fields.nextpagetoken ?? '';
  if (typeof nextPageToken !== 'string') return invalidResponse(operation, empty);
  const items: Doc[] = [];
  for (const value of fields.items) {
    const item = identity(value);
    if (!item) return invalidResponse(operation, empty);
    items.push(item);
  }
  return newQueryBranch('listed', { items, nextPageToken });
}

/** Read one page of doc metadata from Coda. */
export class ListDocsOperation implements Query<ListDocsInput, DocsPage> {
  /** Bind this operation to the provider client. */
  constructor(private readonly client: CodaClient) {}

  /** Return the manifest definition and retry policy. */
  definition() { return ListDocsDefinition; }

  /** Validate the request and return the provider outcome. */
  async invoke(call: Call, input: ListDocsInput): Promise<QueryAttempt<DocsPage>> {
    if (!input) return invalidInput('listDocs', { items: [], nextPageToken: '' });
    return listMetadata(this.client, call, 'listDocs', '/docs', input, false);
  }
}

/** Read one doc from Coda. */
export class GetDocOperation implements Query<GetDocInput, Doc> {
  /** Bind this operation to the provider client. */
  constructor(private readonly client: CodaClient) {}

  /** Return the manifest definition and retry policy. */
  definition() { return GetDocDefinition; }

  /** Validate the request and return the provider outcome. */
  async invoke(call: Call, input: GetDocInput): Promise<QueryAttempt<Doc>> {
    if (!input || !validID(input.docId)) return invalidInput('getDoc', { id: '', name: '' });
    return getMetadata(this.client, call, 'getDoc', `/docs/${input.docId}`);
  }
}

/** Read one page of table metadata from Coda. */
export class ListTablesOperation implements Query<ListTablesInput, TablesPage> {
  /** Bind this operation to the provider client. */
  constructor(private readonly client: CodaClient) {}

  /** Return the manifest definition and retry policy. */
  definition() { return ListTablesDefinition; }

  /** Validate the request and return the provider outcome. */
  async invoke(call: Call, input: ListTablesInput): Promise<QueryAttempt<TablesPage>> {
    if (!input || !validID(input.docId)) return invalidInput('listTables', { items: [], nextPageToken: '' });
    return listMetadata(this.client, call, 'listTables', `/docs/${input.docId}/tables`, input, true);
  }
}

/** Read one table from Coda. */
export class GetTableOperation implements Query<GetTableInput, Table> {
  /** Bind this operation to the provider client. */
  constructor(private readonly client: CodaClient) {}

  /** Return the manifest definition and retry policy. */
  definition() { return GetTableDefinition; }

  /** Validate the request and return the provider outcome. */
  async invoke(call: Call, input: GetTableInput): Promise<QueryAttempt<Table>> {
    if (!input || !validID(input.docId) || !validID(input.tableId)) return invalidInput('getTable', { id: '', name: '' });
    return getMetadata(this.client, call, 'getTable', `/docs/${input.docId}/tables/${input.tableId}`);
  }
}

/** Read one page of column metadata from Coda. */
export class ListColumnsOperation implements Query<ListColumnsInput, ColumnsPage> {
  /** Bind this operation to the provider client. */
  constructor(private readonly client: CodaClient) {}

  /** Return the manifest definition and retry policy. */
  definition() { return ListColumnsDefinition; }

  /** Validate the request and return the provider outcome. */
  async invoke(call: Call, input: ListColumnsInput): Promise<QueryAttempt<ColumnsPage>> {
    if (!input || !validID(input.docId) || !validID(input.tableId)) return invalidInput('listColumns', { items: [], nextPageToken: '' });
    return listMetadata(this.client, call, 'listColumns', `/docs/${input.docId}/tables/${input.tableId}/columns`, input, true);
  }
}
