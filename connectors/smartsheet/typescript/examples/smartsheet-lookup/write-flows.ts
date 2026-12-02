// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type AddColumnInput,
  type AddRowInput,
  type ColumnSummary,
  type CreateFolderInFolderInput,
  type CreateFolderInWorkspaceInput,
  type CreateSheetInFolderInput,
  type CreateSheetInWorkspaceInput,
  type CreateWorkspaceInput,
  type DeleteColumnInput,
  type DeleteColumnOutput,
  type DeleteFolderInput,
  type DeleteFolderOutput,
  type DeleteRowInput,
  type DeleteRowOutput,
  type DeleteSheetInput,
  type DeleteSheetOutput,
  type DeleteWorkspaceInput,
  type DeleteWorkspaceOutput,
  type FolderSummary,
  type SheetRow,
  type SheetSummary,
  type UpdateColumnInput,
  type UpdateFolderInput,
  type UpdateRowInput,
  type UpdateSheetInput,
  type UpdateWorkspaceInput,
  type WorkspaceSummary,
  newAddRowStep,
  newUpdateRowStep,
  newDeleteRowStep,
  newCreateSheetInWorkspaceStep,
  newCreateSheetInFolderStep,
  newUpdateSheetStep,
  newDeleteSheetStep,
  newAddColumnStep,
  newUpdateColumnStep,
  newDeleteColumnStep,
  newCreateFolderInWorkspaceStep,
  newCreateFolderInFolderStep,
  newUpdateFolderStep,
  newDeleteFolderStep,
  newCreateWorkspaceStep,
  newUpdateWorkspaceStep,
  newDeleteWorkspaceStep,
} from '@superdurable/connector-smartsheet';

import { rowResultCodec } from './operations.js';

const ConnectionName = 'smartsheet';


/** Append one text-cell row to a sheet. */
export class AddRowFlow implements Flow<AddRowInput> {
  private readonly completed = new AddRowCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetAddRowTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<AddRowInput> {
    const operation = newAddRowStep<AddRowInput>({
      stepType: 'SmartsheetAddRow',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Append one text-cell row to a sheet." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      added: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class AddRowCompleted implements Step<MutationResult<SheetRow>> {
  readonly inputCodec = rowResultCodec<MutationResult<SheetRow>>();
  getStepType(): string { return 'SmartsheetAddRowCompleted'; }
  execute(context: Context, result: MutationResult<SheetRow>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace text values in one row's cells. */
export class UpdateRowFlow implements Flow<UpdateRowInput> {
  private readonly completed = new UpdateRowCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetUpdateRowTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<UpdateRowInput> {
    const operation = newUpdateRowStep<UpdateRowInput>({
      stepType: 'SmartsheetUpdateRow',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Replace text values in one row's cells." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class UpdateRowCompleted implements Step<MutationResult<SheetRow>> {
  readonly inputCodec = rowResultCodec<MutationResult<SheetRow>>();
  getStepType(): string { return 'SmartsheetUpdateRowCompleted'; }
  execute(context: Context, result: MutationResult<SheetRow>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Remove one row from a sheet. */
export class DeleteRowFlow implements Flow<DeleteRowInput> {
  private readonly completed = new DeleteRowCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetDeleteRowTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<DeleteRowInput> {
    const operation = newDeleteRowStep<DeleteRowInput>({
      stepType: 'SmartsheetDeleteRow',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Remove one row from a sheet." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class DeleteRowCompleted implements Step<MutationResult<DeleteRowOutput>> {
  getStepType(): string { return 'SmartsheetDeleteRowCompleted'; }
  execute(context: Context, result: MutationResult<DeleteRowOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a sheet with one primary text column at a workspace top level. */
export class CreateSheetInWorkspaceFlow implements Flow<CreateSheetInWorkspaceInput> {
  private readonly completed = new CreateSheetInWorkspaceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetCreateSheetInWorkspaceTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<CreateSheetInWorkspaceInput> {
    const operation = newCreateSheetInWorkspaceStep<CreateSheetInWorkspaceInput>({
      stepType: 'SmartsheetCreateSheetInWorkspace',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Create a sheet with one primary text column at a workspace top level." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class CreateSheetInWorkspaceCompleted implements Step<MutationResult<SheetSummary>> {
  getStepType(): string { return 'SmartsheetCreateSheetInWorkspaceCompleted'; }
  execute(context: Context, result: MutationResult<SheetSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a sheet with one primary text column in a folder. */
export class CreateSheetInFolderFlow implements Flow<CreateSheetInFolderInput> {
  private readonly completed = new CreateSheetInFolderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetCreateSheetInFolderTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<CreateSheetInFolderInput> {
    const operation = newCreateSheetInFolderStep<CreateSheetInFolderInput>({
      stepType: 'SmartsheetCreateSheetInFolder',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Create a sheet with one primary text column in a folder." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class CreateSheetInFolderCompleted implements Step<MutationResult<SheetSummary>> {
  getStepType(): string { return 'SmartsheetCreateSheetInFolderCompleted'; }
  execute(context: Context, result: MutationResult<SheetSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace a sheet's display name. */
export class UpdateSheetFlow implements Flow<UpdateSheetInput> {
  private readonly completed = new UpdateSheetCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetUpdateSheetTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<UpdateSheetInput> {
    const operation = newUpdateSheetStep<UpdateSheetInput>({
      stepType: 'SmartsheetUpdateSheet',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Replace a sheet's display name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class UpdateSheetCompleted implements Step<MutationResult<SheetSummary>> {
  getStepType(): string { return 'SmartsheetUpdateSheetCompleted'; }
  execute(context: Context, result: MutationResult<SheetSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete one sheet by ID. */
export class DeleteSheetFlow implements Flow<DeleteSheetInput> {
  private readonly completed = new DeleteSheetCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetDeleteSheetTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<DeleteSheetInput> {
    const operation = newDeleteSheetStep<DeleteSheetInput>({
      stepType: 'SmartsheetDeleteSheet',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Delete one sheet by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class DeleteSheetCompleted implements Step<MutationResult<DeleteSheetOutput>> {
  getStepType(): string { return 'SmartsheetDeleteSheetCompleted'; }
  execute(context: Context, result: MutationResult<DeleteSheetOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Add one text/number column to a sheet. */
export class AddColumnFlow implements Flow<AddColumnInput> {
  private readonly completed = new AddColumnCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetAddColumnTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<AddColumnInput> {
    const operation = newAddColumnStep<AddColumnInput>({
      stepType: 'SmartsheetAddColumn',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Add one text/number column to a sheet." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      added: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class AddColumnCompleted implements Step<MutationResult<ColumnSummary>> {
  getStepType(): string { return 'SmartsheetAddColumnCompleted'; }
  execute(context: Context, result: MutationResult<ColumnSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Rename one column without changing its type. */
export class UpdateColumnFlow implements Flow<UpdateColumnInput> {
  private readonly completed = new UpdateColumnCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetUpdateColumnTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<UpdateColumnInput> {
    const operation = newUpdateColumnStep<UpdateColumnInput>({
      stepType: 'SmartsheetUpdateColumn',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Rename one column without changing its type." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class UpdateColumnCompleted implements Step<MutationResult<ColumnSummary>> {
  getStepType(): string { return 'SmartsheetUpdateColumnCompleted'; }
  execute(context: Context, result: MutationResult<ColumnSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete one column from a sheet. */
export class DeleteColumnFlow implements Flow<DeleteColumnInput> {
  private readonly completed = new DeleteColumnCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetDeleteColumnTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<DeleteColumnInput> {
    const operation = newDeleteColumnStep<DeleteColumnInput>({
      stepType: 'SmartsheetDeleteColumn',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Delete one column from a sheet." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class DeleteColumnCompleted implements Step<MutationResult<DeleteColumnOutput>> {
  getStepType(): string { return 'SmartsheetDeleteColumnCompleted'; }
  execute(context: Context, result: MutationResult<DeleteColumnOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create one folder in a workspace. */
export class CreateFolderInWorkspaceFlow implements Flow<CreateFolderInWorkspaceInput> {
  private readonly completed = new CreateFolderInWorkspaceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetCreateFolderInWorkspaceTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<CreateFolderInWorkspaceInput> {
    const operation = newCreateFolderInWorkspaceStep<CreateFolderInWorkspaceInput>({
      stepType: 'SmartsheetCreateFolderInWorkspace',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Create one folder in a workspace." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class CreateFolderInWorkspaceCompleted implements Step<MutationResult<FolderSummary>> {
  getStepType(): string { return 'SmartsheetCreateFolderInWorkspaceCompleted'; }
  execute(context: Context, result: MutationResult<FolderSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create one nested folder. */
export class CreateFolderInFolderFlow implements Flow<CreateFolderInFolderInput> {
  private readonly completed = new CreateFolderInFolderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetCreateFolderInFolderTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<CreateFolderInFolderInput> {
    const operation = newCreateFolderInFolderStep<CreateFolderInFolderInput>({
      stepType: 'SmartsheetCreateFolderInFolder',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Create one nested folder." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class CreateFolderInFolderCompleted implements Step<MutationResult<FolderSummary>> {
  getStepType(): string { return 'SmartsheetCreateFolderInFolderCompleted'; }
  execute(context: Context, result: MutationResult<FolderSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Rename one folder. */
export class UpdateFolderFlow implements Flow<UpdateFolderInput> {
  private readonly completed = new UpdateFolderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetUpdateFolderTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<UpdateFolderInput> {
    const operation = newUpdateFolderStep<UpdateFolderInput>({
      stepType: 'SmartsheetUpdateFolder',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Rename one folder." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class UpdateFolderCompleted implements Step<MutationResult<FolderSummary>> {
  getStepType(): string { return 'SmartsheetUpdateFolderCompleted'; }
  execute(context: Context, result: MutationResult<FolderSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete one folder. */
export class DeleteFolderFlow implements Flow<DeleteFolderInput> {
  private readonly completed = new DeleteFolderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetDeleteFolderTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<DeleteFolderInput> {
    const operation = newDeleteFolderStep<DeleteFolderInput>({
      stepType: 'SmartsheetDeleteFolder',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Delete one folder." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class DeleteFolderCompleted implements Step<MutationResult<DeleteFolderOutput>> {
  getStepType(): string { return 'SmartsheetDeleteFolderCompleted'; }
  execute(context: Context, result: MutationResult<DeleteFolderOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create one workspace. */
export class CreateWorkspaceFlow implements Flow<CreateWorkspaceInput> {
  private readonly completed = new CreateWorkspaceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetCreateWorkspaceTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<CreateWorkspaceInput> {
    const operation = newCreateWorkspaceStep<CreateWorkspaceInput>({
      stepType: 'SmartsheetCreateWorkspace',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Create one workspace." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class CreateWorkspaceCompleted implements Step<MutationResult<WorkspaceSummary>> {
  getStepType(): string { return 'SmartsheetCreateWorkspaceCompleted'; }
  execute(context: Context, result: MutationResult<WorkspaceSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Rename one workspace. */
export class UpdateWorkspaceFlow implements Flow<UpdateWorkspaceInput> {
  private readonly completed = new UpdateWorkspaceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetUpdateWorkspaceTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<UpdateWorkspaceInput> {
    const operation = newUpdateWorkspaceStep<UpdateWorkspaceInput>({
      stepType: 'SmartsheetUpdateWorkspace',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Rename one workspace." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class UpdateWorkspaceCompleted implements Step<MutationResult<WorkspaceSummary>> {
  getStepType(): string { return 'SmartsheetUpdateWorkspaceCompleted'; }
  execute(context: Context, result: MutationResult<WorkspaceSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete one workspace. */
export class DeleteWorkspaceFlow implements Flow<DeleteWorkspaceInput> {
  private readonly completed = new DeleteWorkspaceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SmartsheetDeleteWorkspaceTypeScript'; }
  /** Register the Smartsheet operation and completion Steps. */
  getSteps(): StepList<DeleteWorkspaceInput> {
    const operation = newDeleteWorkspaceStep<DeleteWorkspaceInput>({
      stepType: 'SmartsheetDeleteWorkspace',
      annotations: { groupId: 'smartsheet', groupLabel: 'Smartsheet', explanation: "Delete one workspace." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:smartsheet group-label:"Smartsheet"
// dex:explanation text:"Return the successful result."
class DeleteWorkspaceCompleted implements Step<MutationResult<DeleteWorkspaceOutput>> {
  getStepType(): string { return 'SmartsheetDeleteWorkspaceCompleted'; }
  execute(context: Context, result: MutationResult<DeleteWorkspaceOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
