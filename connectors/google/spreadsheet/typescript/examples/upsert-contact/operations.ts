// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newGetSpreadsheetStep,
  type GetSpreadsheetInput,
  type SpreadsheetInfo,
  newCreateSpreadsheetStep,
  type CreateSpreadsheetInput,
  newDeleteSpreadsheetStep,
  type DeleteSpreadsheetInput,
  type DeletedSpreadsheet,
  newCreateSheetStep,
  type CreateSheetInput,
  type SpreadsheetTab,
  newDeleteSheetStep,
  type DeleteSheetInput,
  type DeletedSheet,
  newClearValuesStep,
  type ClearValuesInput,
  type ClearedValues,
  newAppendRowStep,
  type AppendRowInput,
  type RowWriteResult,
  newUpdateRowStep,
  type UpdateRowInput,
} from '@superdurable/connector-google-sheets';

const ConnectionName = 'google-sheets-contacts';


/** Read the title and tab identities of a spreadsheet. */
export class GetSpreadsheetFlow implements Flow<GetSpreadsheetInput> {
  private readonly completed = new GetSpreadsheetCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GoogleSheetsGetSpreadsheetTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetSpreadsheetInput> {
    const operation = newGetSpreadsheetStep<GetSpreadsheetInput>({
      stepType: 'GoogleSheetsGetSpreadsheet',
      annotations: { groupId: 'google-sheets', groupLabel: 'Google Sheets',
        explanation: 'Read the title and tab identities of a spreadsheet.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-sheets group-label:"Google Sheets"
// dex:explanation text:"Return the found result."
class GetSpreadsheetCompleted implements Step<QueryResult<SpreadsheetInfo>> {
  readonly inputCodec = jsonCodec<QueryResult<SpreadsheetInfo>>();
  getStepType(): string { return 'GoogleSheetsGetSpreadsheetCompleted'; }
  execute(_context: Context, result: QueryResult<SpreadsheetInfo>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a spreadsheet with the supplied title. */
export class CreateSpreadsheetFlow implements Flow<CreateSpreadsheetInput> {
  private readonly completed = new CreateSpreadsheetCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GoogleSheetsCreateSpreadsheetTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateSpreadsheetInput> {
    const operation = newCreateSpreadsheetStep<CreateSpreadsheetInput>({
      stepType: 'GoogleSheetsCreateSpreadsheet',
      annotations: { groupId: 'google-sheets', groupLabel: 'Google Sheets',
        explanation: 'Create a spreadsheet with the supplied title.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-sheets group-label:"Google Sheets"
// dex:explanation text:"Return the created result."
class CreateSpreadsheetCompleted implements Step<MutationResult<SpreadsheetInfo>> {
  readonly inputCodec = jsonCodec<MutationResult<SpreadsheetInfo>>();
  getStepType(): string { return 'GoogleSheetsCreateSpreadsheetCompleted'; }
  execute(_context: Context, result: MutationResult<SpreadsheetInfo>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete an app-accessible spreadsheet. */
export class DeleteSpreadsheetFlow implements Flow<DeleteSpreadsheetInput> {
  private readonly completed = new DeleteSpreadsheetCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GoogleSheetsDeleteSpreadsheetTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteSpreadsheetInput> {
    const operation = newDeleteSpreadsheetStep<DeleteSpreadsheetInput>({
      stepType: 'GoogleSheetsDeleteSpreadsheet',
      annotations: { groupId: 'google-sheets', groupLabel: 'Google Sheets',
        explanation: 'Delete an app-accessible spreadsheet.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-sheets group-label:"Google Sheets"
// dex:explanation text:"Return the deleted result."
class DeleteSpreadsheetCompleted implements Step<MutationResult<DeletedSpreadsheet>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedSpreadsheet>>();
  getStepType(): string { return 'GoogleSheetsDeleteSpreadsheetCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedSpreadsheet>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a tab with a stable numeric identity. */
export class CreateSheetFlow implements Flow<CreateSheetInput> {
  private readonly completed = new CreateSheetCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GoogleSheetsCreateSheetTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateSheetInput> {
    const operation = newCreateSheetStep<CreateSheetInput>({
      stepType: 'GoogleSheetsCreateSheet',
      annotations: { groupId: 'google-sheets', groupLabel: 'Google Sheets',
        explanation: 'Create a tab with a stable numeric identity.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-sheets group-label:"Google Sheets"
// dex:explanation text:"Return the created result."
class CreateSheetCompleted implements Step<MutationResult<SpreadsheetTab>> {
  readonly inputCodec = jsonCodec<MutationResult<SpreadsheetTab>>();
  getStepType(): string { return 'GoogleSheetsCreateSheetCompleted'; }
  execute(_context: Context, result: MutationResult<SpreadsheetTab>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete a tab by its stable numeric identity. */
export class DeleteSheetFlow implements Flow<DeleteSheetInput> {
  private readonly completed = new DeleteSheetCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GoogleSheetsDeleteSheetTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteSheetInput> {
    const operation = newDeleteSheetStep<DeleteSheetInput>({
      stepType: 'GoogleSheetsDeleteSheet',
      annotations: { groupId: 'google-sheets', groupLabel: 'Google Sheets',
        explanation: 'Delete a tab by its stable numeric identity.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-sheets group-label:"Google Sheets"
// dex:explanation text:"Return the deleted result."
class DeleteSheetCompleted implements Step<MutationResult<DeletedSheet>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedSheet>>();
  getStepType(): string { return 'GoogleSheetsDeleteSheetCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedSheet>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Clear the cell values in one spreadsheet range. */
export class ClearValuesFlow implements Flow<ClearValuesInput> {
  private readonly completed = new ClearValuesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GoogleSheetsClearValuesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ClearValuesInput> {
    const operation = newClearValuesStep<ClearValuesInput>({
      stepType: 'GoogleSheetsClearValues',
      annotations: { groupId: 'google-sheets', groupLabel: 'Google Sheets',
        explanation: 'Clear the cell values in one spreadsheet range.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      cleared: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-sheets group-label:"Google Sheets"
// dex:explanation text:"Return the cleared result."
class ClearValuesCompleted implements Step<MutationResult<ClearedValues>> {
  readonly inputCodec = jsonCodec<MutationResult<ClearedValues>>();
  getStepType(): string { return 'GoogleSheetsClearValuesCompleted'; }
  execute(_context: Context, result: MutationResult<ClearedValues>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Append a row of raw cell values. */
export class AppendRowFlow implements Flow<AppendRowInput> {
  private readonly completed = new AppendRowCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GoogleSheetsAppendRowTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<AppendRowInput> {
    const operation = newAppendRowStep<AppendRowInput>({
      stepType: 'GoogleSheetsAppendRow',
      annotations: { groupId: 'google-sheets', groupLabel: 'Google Sheets',
        explanation: 'Append a row of raw cell values.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      appended: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-sheets group-label:"Google Sheets"
// dex:explanation text:"Return the appended result."
class AppendRowCompleted implements Step<MutationResult<RowWriteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<RowWriteResult>>();
  getStepType(): string { return 'GoogleSheetsAppendRowCompleted'; }
  execute(_context: Context, result: MutationResult<RowWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace cell values at a known row position. */
export class UpdateRowFlow implements Flow<UpdateRowInput> {
  private readonly completed = new UpdateRowCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'GoogleSheetsUpdateRowTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateRowInput> {
    const operation = newUpdateRowStep<UpdateRowInput>({
      stepType: 'GoogleSheetsUpdateRow',
      annotations: { groupId: 'google-sheets', groupLabel: 'Google Sheets',
        explanation: 'Replace cell values at a known row position.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:google-sheets group-label:"Google Sheets"
// dex:explanation text:"Return the updated result."
class UpdateRowCompleted implements Step<MutationResult<RowWriteResult>> {
  readonly inputCodec = jsonCodec<MutationResult<RowWriteResult>>();
  getStepType(): string { return 'GoogleSheetsUpdateRowCompleted'; }
  execute(_context: Context, result: MutationResult<RowWriteResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}
