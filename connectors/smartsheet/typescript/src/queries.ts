// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { Call, QueryAttempt, QueryDefinition } from '@superdurable/connectors-sdk';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { array, branch, object, parseProviderJSON, string, type Client } from './client.js';

interface ResourceQuerySpec<Input, Output> {
  definition: QueryDefinition;
  empty: () => Output;
  success: 'found' | 'listed';
  invalidInput: string;
  path: (input: Input) => string | undefined;
  decode: (body: Record<string, unknown>) => Output;
}

class ResourceQuery<Input, Output> {
  constructor(private readonly client: Client, private readonly spec: ResourceQuerySpec<Input, Output>) {}

  /** Return the generated Query contract. */
  definition(): QueryDefinition { return this.spec.definition; }

  /** Resolve the request and classify the provider response. */
  async invoke(call: Call, input: Input): Promise<QueryAttempt<Output>> {
    const { empty, success, invalidInput, decode } = this.spec;
    const path = this.spec.path(input);
    if (path === undefined) return branch(call, 'defect', empty(), 'VALIDATION', invalidInput);
    return this.client.invokeGet(call, path, empty(), success, success === 'found' ? 'notFound' : 'providerRejected',
      body => decode(object(parseProviderJSON(Buffer.from(body).toString('utf8')))));
  }
}

/** Read one row and preserve the provider's cell values. */
export class GetRowOperation extends ResourceQuery<models.GetRowInput, models.SheetRow> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, {
      definition: definitions.GetRowDefinition, empty: () => ({ id: 0, cells: [] }), success: 'found',
      invalidInput: 'sheetId and rowId must be positive safe integers',
      path: ({ sheetId, rowId }) => isValidID(sheetId) && isValidID(rowId) ? `/sheets/${sheetId}/rows/${rowId}` : undefined,
      decode: decodeSheetRow,
    });
  }
}

/** Read one numbered page of a sheet's column definitions. */
export class ListColumnsOperation extends ResourceQuery<models.ListColumnsInput, models.ColumnPage> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, {
      definition: definitions.ListColumnsDefinition, empty: () => ({ columns: [], pageNumber: 0, totalCount: 0 }),
      success: 'listed', invalidInput: 'sheet ID or page is invalid',
      path: ({ sheetId, page = 0 }) => isValidID(sheetId) && Number.isSafeInteger(page) && page >= 0
        ? `/sheets/${sheetId}/columns?page=${page || 1}` : undefined,
      decode: body => {
        const pageNumber = readInteger(body.pageNumber), totalCount = readInteger(body.totalCount);
        if (pageNumber < 1 || totalCount < 0) throw new TypeError('invalid Smartsheet column pagination');
        return { columns: entries(body).map(decodeColumn), pageNumber, totalCount };
      },
    });
  }
}

/** Read one column's identity, heading, and provider type. */
export class GetColumnOperation extends ResourceQuery<models.GetColumnInput, models.ColumnSummary> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, {
      definition: definitions.GetColumnDefinition, empty: () => ({ id: 0, title: '', type: '' }), success: 'found',
      invalidInput: 'sheet or column ID is invalid',
      path: ({ sheetId, columnId }) => isValidID(sheetId) && isValidID(columnId) ? `/sheets/${sheetId}/columns/${columnId}` : undefined,
      decode: decodeColumn,
    });
  }
}

/** Read one folder's identity and display name. */
export class GetFolderOperation extends ResourceQuery<models.GetFolderInput, models.FolderSummary> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, {
      definition: definitions.GetFolderDefinition, empty: () => ({ id: 0, name: '' }), success: 'found',
      invalidInput: 'folder ID is invalid',
      path: ({ folderId }) => isValidID(folderId) ? `/folders/${folderId}/metadata` : undefined,
      decode: decodeNamedResource,
    });
  }
}

/** List workspaces and retain the provider's continuation token. */
export class ListWorkspacesOperation extends ResourceQuery<models.ListWorkspacesInput, models.WorkspacePage> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, {
      definition: definitions.ListWorkspacesDefinition, empty: () => ({ workspaces: [], lastKey: '' }),
      success: 'listed', invalidInput: 'workspace page selection is invalid',
      path: ({ maxItems = 0, lastKey = '' }) => {
        const maximum = maxItems === 0 ? 100 : maxItems;
        if (!Number.isInteger(maximum) || maximum < 100 || maximum > 1000 || typeof lastKey !== 'string' ||
          Buffer.byteLength(lastKey) > 1024 || /\p{Cs}/u.test(lastKey)) return undefined;
        const path = `/workspaces?paginationType=token&maxItems=${maximum}`;
        return lastKey ? `${path}&lastKey=${encodeQueryValue(lastKey)}` : path;
      },
      decode: body => ({ workspaces: entries(body).map(decodeNamedResource), lastKey: string(body.lastKey) }),
    });
  }
}

/** Read one workspace's identity and display name. */
export class GetWorkspaceOperation extends ResourceQuery<models.GetWorkspaceInput, models.WorkspaceSummary> {
  /** Bind the provider client. */
  constructor(client: Client) {
    super(client, {
      definition: definitions.GetWorkspaceDefinition, empty: () => ({ id: 0, name: '' }), success: 'found',
      invalidInput: 'workspace ID is invalid',
      path: ({ workspaceId }) => isValidID(workspaceId) ? `/workspaces/${workspaceId}/metadata` : undefined,
      decode: decodeNamedResource,
    });
  }
}

/** Common Smartsheet resource projection. @internal */
export function isValidID(value: number): boolean { return Number.isSafeInteger(value) && value > 0; }

/** Common Smartsheet resource projection. @internal */
export function decodeSheetRow(value: unknown): models.SheetRow {
  const row = object(value);
  const id = readInteger(row.id), cells = array(row.cells);
  if (!isValidID(id) || !cells) throw new TypeError('invalid Smartsheet row');
  return { id, cells };
}

/** Common Smartsheet resource projection. @internal */
export function decodeColumn(value: unknown): models.ColumnSummary {
  const column = object(value);
  const id = readInteger(column.id), title = string(column.title), type = string(column.type);
  if (!isValidID(id) || !title || !type) throw new TypeError('invalid Smartsheet column');
  return { id, title, type };
}

/** Common Smartsheet resource projection. @internal */
export function decodeNamedResource(value: unknown): { id: number; name: string } {
  const resource = object(value);
  const id = readInteger(resource.id), name = string(resource.name);
  if (!isValidID(id) || !name) throw new TypeError('invalid Smartsheet metadata');
  return { id, name };
}

function entries(page: Record<string, unknown>): unknown[] {
  const data = array(page.data);
  if (!data) throw new TypeError('missing Smartsheet page data');
  return data;
}

/** Common Smartsheet resource projection. @internal */
export function readInteger(value: unknown): number {
  if (value == null) return 0;
  const nativeJSON = JSON as typeof JSON & { isRawJSON(value: unknown): value is { rawJSON: string } };
  if (!nativeJSON.isRawJSON(value) || !/^-?(?:0|[1-9][0-9]*)$/.test(value.rawJSON)) throw new TypeError('integer expected');
  const number = Number(value.rawJSON);
  if (!Number.isSafeInteger(number)) throw new TypeError('safe integer expected');
  return number;
}

function encodeQueryValue(value: string): string {
  return encodeURIComponent(value).replace(/%20/g, '+').replace(/[!'()*]/g,
    character => '%' + character.charCodeAt(0).toString(16).toUpperCase());
}
