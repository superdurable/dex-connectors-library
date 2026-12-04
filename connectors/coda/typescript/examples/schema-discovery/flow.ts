// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { type Connection, type Operations, newGetDocStep, newGetTableStep, newListColumnsStep, newListDocsStep, newListTablesStep, type ColumnsPage, type Doc, type DocsPage, type GetDocInput, type GetTableInput, type ListColumnsInput, type ListDocsInput, type ListTablesInput, type Table, type TablesPage } from '@superdurable/connector-coda';

/** Static Dex Web connection name for schema discovery. */
export const ConnectionName = 'coda';
const documentID = new Attribute<string>('coda-schema-document-id', jsonCodec<string>());

// dex:group group-id:coda group-label:"Coda"
// dex:explanation text:"Select the first document or finish when the page is empty."
class SelectDocument implements Step<QueryResult<DocsPage>> {
  getStepType(): string { return 'CodaSelectDocument'; }
  execute(_context: Context, result: QueryResult<DocsPage>): StepDecision {
    const [doc] = result.value.items ?? [];
    return doc ? goTo(new StepRef('GetCodaDocument'), { docId: doc.id }) : gracefulComplete({ items: [], nextPageToken: '' });
  }
}

// dex:group group-id:coda group-label:"Coda"
// dex:explanation text:"Keep the document ID and request its first table."
class OpenDocument implements Step<QueryResult<Doc>> {
  getStepType(): string { return 'CodaOpenDocument'; }
  execute(context: Context, result: QueryResult<Doc>): StepDecision {
    documentID.set(context, result.value.id);
    return goTo(new StepRef('ListCodaTables'), { docId: result.value.id, limit: 1 });
  }
}

// dex:group group-id:coda group-label:"Coda"
// dex:explanation text:"Select the first table or finish when the document has none."
class SelectTable implements Step<QueryResult<TablesPage>> {
  getStepType(): string { return 'CodaSelectTable'; }
  execute(context: Context, result: QueryResult<TablesPage>): StepDecision {
    const [table] = result.value.items ?? [];
    return table ? goTo(new StepRef('GetCodaTable'), { docId: documentID.get(context), tableId: table.id }) : gracefulComplete({ items: [], nextPageToken: '' });
  }
}

// dex:group group-id:coda group-label:"Coda"
// dex:explanation text:"Request the first page of columns in the selected table."
class OpenTable implements Step<QueryResult<Table>> {
  getStepType(): string { return 'CodaOpenTable'; }
  execute(context: Context, result: QueryResult<Table>): StepDecision {
    return goTo(new StepRef('ListCodaColumns'), { docId: documentID.get(context), tableId: result.value.id });
  }
}

// dex:group group-id:coda group-label:"Coda"
// dex:explanation text:"Return column identities and the next page token."
class ReturnColumns implements Step<QueryResult<ColumnsPage>> {
  getStepType(): string { return 'CodaReturnColumns'; }
  execute(_context: Context, result: QueryResult<ColumnsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}

/** Discover one accessible table and return its first column page. */
export class TableSchemaFlow implements Flow<ListDocsInput> {
  private readonly selectDocument = new SelectDocument();
  private readonly listDocs;
  private readonly openDocument = new OpenDocument();
  private readonly getDoc;
  private readonly selectTable = new SelectTable();
  private readonly listTables;
  private readonly openTable = new OpenTable();
  private readonly getTable;
  private readonly returnColumns = new ReturnColumns();
  private readonly listColumns;

  /** Bind the five discovery queries to the Worker connection. */
  constructor(connection: Connection<Operations>) {
    this.listDocs = newListDocsStep<ListDocsInput>({
      stepType: 'ListCodaDocuments', connection, connectionName: ConnectionName,
      annotations: { groupId: 'coda', groupLabel: 'Coda', explanation: 'List Documents.' },
      mapToOperationInput: request => request, listed: new StepRef('CodaSelectDocument'),
    });
    this.getDoc = newGetDocStep<GetDocInput>({
      stepType: 'GetCodaDocument', connection, connectionName: ConnectionName,
      annotations: { groupId: 'coda', groupLabel: 'Coda', explanation: 'Read Document.' },
      mapToOperationInput: request => request, found: new StepRef('CodaOpenDocument'),
    });
    this.listTables = newListTablesStep<ListTablesInput>({
      stepType: 'ListCodaTables', connection, connectionName: ConnectionName,
      annotations: { groupId: 'coda', groupLabel: 'Coda', explanation: 'List Tables.' },
      mapToOperationInput: request => request, listed: new StepRef('CodaSelectTable'),
    });
    this.getTable = newGetTableStep<GetTableInput>({
      stepType: 'GetCodaTable', connection, connectionName: ConnectionName,
      annotations: { groupId: 'coda', groupLabel: 'Coda', explanation: 'Read Table.' },
      mapToOperationInput: request => request, found: new StepRef('CodaOpenTable'),
    });
    this.listColumns = newListColumnsStep<ListColumnsInput>({
      stepType: 'ListCodaColumns', connection, connectionName: ConnectionName,
      annotations: { groupId: 'coda', groupLabel: 'Coda', explanation: 'List Columns.' },
      mapToOperationInput: request => request, listed: new StepRef('CodaReturnColumns'),
    });
  }

  getFlowType(): string { return 'TypeScriptCodaTableSchema'; }
  getSteps(): StepList<ListDocsInput> {
    return StepList.startStep(this.listDocs).otherSteps(
      this.selectDocument,
      this.getDoc,
      this.openDocument,
      this.listTables,
      this.selectTable,
      this.getTable,
      this.openTable,
      this.listColumns,
      this.returnColumns,
    );
  }
  getPersistenceSchema(): PersistenceSchema { return { attributes: [documentID] }; }
}
