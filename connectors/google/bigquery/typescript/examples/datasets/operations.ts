// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newGetDatasetStep,
  type GetDatasetInput,
  type Dataset,
  newListTablesStep,
  type ListTablesInput,
  type TablesPage,
  newGetTableStep,
  type GetTableInput,
  type Table,
  newListTableRowsStep,
  type ListTableRowsInput,
  type TableRowsPage,
  newRunReadQueryStep,
  type RunReadQueryInput,
  type QueryResultsPage,
  newGetQueryResultsStep,
  type GetQueryResultsInput,
} from '@superdurable/connector-google-bigquery';

const ConnectionName = 'google-bigquery';


/** Read one dataset by project and dataset ID. */
export class GetDatasetFlow implements Flow<GetDatasetInput> {
  private readonly completed = new GetDatasetCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BigQueryGetDatasetTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetDatasetInput> {
    const operation = newGetDatasetStep<GetDatasetInput>({
      stepType: 'BigQueryGetDataset',
      annotations: { groupId: 'google-bigquery', groupLabel: 'BigQuery',
        explanation: 'Read one dataset by project and dataset ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-bigquery group-label:"BigQuery"
// dex:explanation text:"Return the found result."
class GetDatasetCompleted implements Step<QueryResult<Dataset>> {
  readonly inputCodec = jsonCodec<QueryResult<Dataset>>();
  getStepType(): string { return 'BigQueryGetDatasetCompleted'; }
  execute(_context: Context, result: QueryResult<Dataset>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one page of table identities from a dataset. */
export class ListTablesFlow implements Flow<ListTablesInput> {
  private readonly completed = new ListTablesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BigQueryListTablesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListTablesInput> {
    const operation = newListTablesStep<ListTablesInput>({
      stepType: 'BigQueryListTables',
      annotations: { groupId: 'google-bigquery', groupLabel: 'BigQuery',
        explanation: 'Read one page of table identities from a dataset.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-bigquery group-label:"BigQuery"
// dex:explanation text:"Return the listed result."
class ListTablesCompleted implements Step<QueryResult<TablesPage>> {
  readonly inputCodec = jsonCodec<QueryResult<TablesPage>>();
  getStepType(): string { return 'BigQueryListTablesCompleted'; }
  execute(_context: Context, result: QueryResult<TablesPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one table and its top-level schema. */
export class GetTableFlow implements Flow<GetTableInput> {
  private readonly completed = new GetTableCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BigQueryGetTableTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetTableInput> {
    const operation = newGetTableStep<GetTableInput>({
      stepType: 'BigQueryGetTable',
      annotations: { groupId: 'google-bigquery', groupLabel: 'BigQuery',
        explanation: 'Read one table and its top-level schema.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-bigquery group-label:"BigQuery"
// dex:explanation text:"Return the found result."
class GetTableCompleted implements Step<QueryResult<Table>> {
  readonly inputCodec = jsonCodec<QueryResult<Table>>();
  getStepType(): string { return 'BigQueryGetTableCompleted'; }
  execute(_context: Context, result: QueryResult<Table>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one bounded page of table rows. */
export class ListTableRowsFlow implements Flow<ListTableRowsInput> {
  private readonly completed = new ListTableRowsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BigQueryListTableRowsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListTableRowsInput> {
    const operation = newListTableRowsStep<ListTableRowsInput>({
      stepType: 'BigQueryListTableRows',
      annotations: { groupId: 'google-bigquery', groupLabel: 'BigQuery',
        explanation: 'Read one bounded page of table rows.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-bigquery group-label:"BigQuery"
// dex:explanation text:"Return the listed result."
class ListTableRowsCompleted implements Step<QueryResult<TableRowsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<TableRowsPage>>();
  getStepType(): string { return 'BigQueryListTableRowsCompleted'; }
  execute(_context: Context, result: QueryResult<TableRowsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Submit one SELECT statement with a billing ceiling. */
export class RunReadQueryFlow implements Flow<RunReadQueryInput> {
  private readonly completed = new RunReadQueryCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BigQueryRunReadQueryTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<RunReadQueryInput> {
    const operation = newRunReadQueryStep<RunReadQueryInput>({
      stepType: 'BigQueryRunReadQuery',
      annotations: { groupId: 'google-bigquery', groupLabel: 'BigQuery',
        explanation: 'Submit one SELECT statement with a billing ceiling.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      completed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-bigquery group-label:"BigQuery"
// dex:explanation text:"Return the completed result."
class RunReadQueryCompleted implements Step<QueryResult<QueryResultsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<QueryResultsPage>>();
  getStepType(): string { return 'BigQueryRunReadQueryCompleted'; }
  execute(_context: Context, result: QueryResult<QueryResultsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one result page for a query job. */
export class GetQueryResultsFlow implements Flow<GetQueryResultsInput> {
  private readonly completed = new GetQueryResultsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BigQueryGetQueryResultsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetQueryResultsInput> {
    const operation = newGetQueryResultsStep<GetQueryResultsInput>({
      stepType: 'BigQueryGetQueryResults',
      annotations: { groupId: 'google-bigquery', groupLabel: 'BigQuery',
        explanation: 'Read one result page for a query job.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      completed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-bigquery group-label:"BigQuery"
// dex:explanation text:"Return the completed result."
class GetQueryResultsCompleted implements Step<QueryResult<QueryResultsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<QueryResultsPage>>();
  getStepType(): string { return 'BigQueryGetQueryResultsCompleted'; }
  execute(_context: Context, result: QueryResult<QueryResultsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
