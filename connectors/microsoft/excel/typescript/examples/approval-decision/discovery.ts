// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newListTableColumnsStep,
  type ListTableColumnsInput,
  type ListTableColumnsOutput,
  newFindTableRowStep,
  type FindTableRowInput,
  type FindTableRowOutput,
  newListWorksheetsStep,
  type ListWorksheetsInput,
  type ListWorksheetsOutput,
  newListWorkbooksStep,
  type ListWorkbooksInput,
  type ListWorkbooksOutput,
  newCreateWorksheetStep,
  type CreateWorksheetInput,
  type CreateWorksheetOutput,
} from '@superdurable/connector-microsoft-excel';

const ConnectionName = 'approvals';


/** Read the ordered columns of one Excel table. */
export class ListTableColumnsFlow implements Flow<ListTableColumnsInput> {
  private readonly completed = new ListTableColumnsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ExcelListTableColumnsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListTableColumnsInput> {
    const operation = newListTableColumnsStep<ListTableColumnsInput>({
      stepType: 'ExcelListTableColumns',
      annotations: { groupId: 'excel-workbook', groupLabel: 'Excel workbook',
        explanation: 'Read the ordered columns of one Excel table.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:excel-workbook group-label:"Excel workbook"
// dex:explanation text:"Return the listed result."
class ListTableColumnsCompleted implements Step<QueryResult<ListTableColumnsOutput>> {
  readonly inputCodec = jsonCodec<QueryResult<ListTableColumnsOutput>>();
  getStepType(): string { return 'ExcelListTableColumnsCompleted'; }
  execute(_context: Context, result: QueryResult<ListTableColumnsOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Find the first row with the exact typed column value. */
export class FindTableRowFlow implements Flow<FindTableRowInput> {
  private readonly completed = new FindTableRowCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ExcelFindTableRowTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<FindTableRowInput> {
    const operation = newFindTableRowStep<FindTableRowInput>({
      stepType: 'ExcelFindTableRow',
      annotations: { groupId: 'excel-workbook', groupLabel: 'Excel workbook',
        explanation: 'Find the first row with the exact typed column value.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:excel-workbook group-label:"Excel workbook"
// dex:explanation text:"Return the found result."
class FindTableRowCompleted implements Step<QueryResult<FindTableRowOutput>> {
  readonly inputCodec = jsonCodec<QueryResult<FindTableRowOutput>>();
  getStepType(): string { return 'ExcelFindTableRowCompleted'; }
  execute(_context: Context, result: QueryResult<FindTableRowOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List the worksheets of one Excel workbook. */
export class ListWorksheetsFlow implements Flow<ListWorksheetsInput> {
  private readonly completed = new ListWorksheetsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ExcelListWorksheetsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListWorksheetsInput> {
    const operation = newListWorksheetsStep<ListWorksheetsInput>({
      stepType: 'ExcelListWorksheets',
      annotations: { groupId: 'excel-workbook', groupLabel: 'Excel workbook',
        explanation: 'List the worksheets of one Excel workbook.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:excel-workbook group-label:"Excel workbook"
// dex:explanation text:"Return the listed result."
class ListWorksheetsCompleted implements Step<QueryResult<ListWorksheetsOutput>> {
  readonly inputCodec = jsonCodec<QueryResult<ListWorksheetsOutput>>();
  getStepType(): string { return 'ExcelListWorksheetsCompleted'; }
  execute(_context: Context, result: QueryResult<ListWorksheetsOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Search one page of Excel workbooks in a drive. */
export class ListWorkbooksFlow implements Flow<ListWorkbooksInput> {
  private readonly completed = new ListWorkbooksCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ExcelListWorkbooksTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListWorkbooksInput> {
    const operation = newListWorkbooksStep<ListWorkbooksInput>({
      stepType: 'ExcelListWorkbooks',
      annotations: { groupId: 'excel-workbook', groupLabel: 'Excel workbook',
        explanation: 'Search one page of Excel workbooks in a drive.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:excel-workbook group-label:"Excel workbook"
// dex:explanation text:"Return the listed result."
class ListWorkbooksCompleted implements Step<QueryResult<ListWorkbooksOutput>> {
  readonly inputCodec = jsonCodec<QueryResult<ListWorkbooksOutput>>();
  getStepType(): string { return 'ExcelListWorkbooksCompleted'; }
  execute(_context: Context, result: QueryResult<ListWorkbooksOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Add a named worksheet with a durable send cap. */
export class CreateWorksheetFlow implements Flow<CreateWorksheetInput> {
  private readonly completed = new CreateWorksheetCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ExcelCreateWorksheetTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateWorksheetInput> {
    const operation = newCreateWorksheetStep<CreateWorksheetInput>({
      stepType: 'ExcelCreateWorksheet',
      annotations: { groupId: 'excel-workbook', groupLabel: 'Excel workbook',
        explanation: 'Add a named worksheet with a durable send cap.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:excel-workbook group-label:"Excel workbook"
// dex:explanation text:"Return the created result."
class CreateWorksheetCompleted implements Step<MutationResult<CreateWorksheetOutput>> {
  readonly inputCodec = jsonCodec<MutationResult<CreateWorksheetOutput>>();
  getStepType(): string { return 'ExcelCreateWorksheetCompleted'; }
  execute(_context: Context, result: MutationResult<CreateWorksheetOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}
