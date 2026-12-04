// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newCopyFileStep,
  type CopyFileInput,
  type CopyFileOutput,
  newRenameItemStep,
  type RenameItemInput,
  type RenameItemOutput,
  newMoveItemStep,
  type MoveItemInput,
  type MoveItemOutput,
  newDeleteItemStep,
  type DeleteItemInput,
  type DeleteItemOutput,
} from '@superdurable/connector-microsoft-onedrive';

const ConnectionName = 'onedrive-files';


/** Queue a copy after checking the destination path. */
export class CopyFileFlow implements Flow<CopyFileInput> {
  private readonly completed = new CopyFileCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OneDriveCopyFileTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CopyFileInput> {
    const operation = newCopyFileStep<CopyFileInput>({
      stepType: 'OneDriveCopyFile',
      annotations: { groupId: 'onedrive-items', groupLabel: 'OneDrive items',
        explanation: 'Queue a copy after checking the destination path.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      queued: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:onedrive-items group-label:"OneDrive items"
// dex:explanation text:"Return the queued result."
class CopyFileCompleted implements Step<MutationResult<CopyFileOutput>> {
  readonly inputCodec = jsonCodec<MutationResult<CopyFileOutput>>();
  getStepType(): string { return 'OneDriveCopyFileCompleted'; }
  execute(_context: Context, result: MutationResult<CopyFileOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set the absolute name of a file or folder. */
export class RenameItemFlow implements Flow<RenameItemInput> {
  private readonly completed = new RenameItemCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OneDriveRenameItemTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<RenameItemInput> {
    const operation = newRenameItemStep<RenameItemInput>({
      stepType: 'OneDriveRenameItem',
      annotations: { groupId: 'onedrive-items', groupLabel: 'OneDrive items',
        explanation: 'Set the absolute name of a file or folder.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      renamed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:onedrive-items group-label:"OneDrive items"
// dex:explanation text:"Return the renamed result."
class RenameItemCompleted implements Step<MutationResult<RenameItemOutput>> {
  readonly inputCodec = jsonCodec<MutationResult<RenameItemOutput>>();
  getStepType(): string { return 'OneDriveRenameItemCompleted'; }
  execute(_context: Context, result: MutationResult<RenameItemOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Move a file or folder to the requested parent. */
export class MoveItemFlow implements Flow<MoveItemInput> {
  private readonly completed = new MoveItemCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OneDriveMoveItemTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<MoveItemInput> {
    const operation = newMoveItemStep<MoveItemInput>({
      stepType: 'OneDriveMoveItem',
      annotations: { groupId: 'onedrive-items', groupLabel: 'OneDrive items',
        explanation: 'Move a file or folder to the requested parent.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      moved: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:onedrive-items group-label:"OneDrive items"
// dex:explanation text:"Return the moved result."
class MoveItemCompleted implements Step<MutationResult<MoveItemOutput>> {
  readonly inputCodec = jsonCodec<MutationResult<MoveItemOutput>>();
  getStepType(): string { return 'OneDriveMoveItemCompleted'; }
  execute(_context: Context, result: MutationResult<MoveItemOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Move the item to the recycle bin. */
export class DeleteItemFlow implements Flow<DeleteItemInput> {
  private readonly completed = new DeleteItemCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OneDriveDeleteItemTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteItemInput> {
    const operation = newDeleteItemStep<DeleteItemInput>({
      stepType: 'OneDriveDeleteItem',
      annotations: { groupId: 'onedrive-items', groupLabel: 'OneDrive items',
        explanation: 'Move the item to the recycle bin.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:onedrive-items group-label:"OneDrive items"
// dex:explanation text:"Return the deleted result."
class DeleteItemCompleted implements Step<MutationResult<DeleteItemOutput>> {
  readonly inputCodec = jsonCodec<MutationResult<DeleteItemOutput>>();
  getStepType(): string { return 'OneDriveDeleteItemCompleted'; }
  execute(_context: Context, result: MutationResult<DeleteItemOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}
