// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newSearchFilesStep,
  type SearchFilesInput,
  type SearchFilesPage,
  newEnsureFolderStep,
  type EnsureFolderInput,
  type EnsuredFolder,
  newDeletePathStep,
  type DeletePathInput,
  type DeletedPath,
  newCopyPathStep,
  type TransferPathInput,
  type EntryMetadata,
  newMovePathStep,
} from '@superdurable/connector-dropbox';

const ConnectionName = 'dropbox';


/** Search one page of file and folder names. */
export class SearchFilesFlow implements Flow<SearchFilesInput> {
  private readonly completed = new SearchFilesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DropboxSearchFilesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SearchFilesInput> {
    const operation = newSearchFilesStep<SearchFilesInput>({
      stepType: 'DropboxSearchFiles',
      annotations: { groupId: 'dropbox-files', groupLabel: 'Dropbox files',
        explanation: 'Search one page of file and folder names.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:dropbox-files group-label:"Dropbox files"
// dex:explanation text:"Return the found result."
class SearchFilesCompleted implements Step<QueryResult<SearchFilesPage>> {
  readonly inputCodec = jsonCodec<QueryResult<SearchFilesPage>>();
  getStepType(): string { return 'DropboxSearchFilesCompleted'; }
  execute(_context: Context, result: QueryResult<SearchFilesPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Ensure a folder exists at the requested path. */
export class EnsureFolderFlow implements Flow<EnsureFolderInput> {
  private readonly completed = new EnsureFolderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DropboxEnsureFolderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<EnsureFolderInput> {
    const operation = newEnsureFolderStep<EnsureFolderInput>({
      stepType: 'DropboxEnsureFolder',
      annotations: { groupId: 'dropbox-files', groupLabel: 'Dropbox files',
        explanation: 'Ensure a folder exists at the requested path.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      ensured: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:dropbox-files group-label:"Dropbox files"
// dex:explanation text:"Return the ensured result."
class EnsureFolderCompleted implements Step<MutationResult<EnsuredFolder>> {
  readonly inputCodec = jsonCodec<MutationResult<EnsuredFolder>>();
  getStepType(): string { return 'DropboxEnsureFolderCompleted'; }
  execute(_context: Context, result: MutationResult<EnsuredFolder>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Ensure the requested file or folder is absent. */
export class DeletePathFlow implements Flow<DeletePathInput> {
  private readonly completed = new DeletePathCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DropboxDeletePathTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeletePathInput> {
    const operation = newDeletePathStep<DeletePathInput>({
      stepType: 'DropboxDeletePath',
      annotations: { groupId: 'dropbox-files', groupLabel: 'Dropbox files',
        explanation: 'Ensure the requested file or folder is absent.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:dropbox-files group-label:"Dropbox files"
// dex:explanation text:"Return the deleted result."
class DeletePathCompleted implements Step<MutationResult<DeletedPath>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedPath>>();
  getStepType(): string { return 'DropboxDeletePathCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedPath>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Copy an entry to an exact destination path. */
export class CopyPathFlow implements Flow<TransferPathInput> {
  private readonly completed = new CopyPathCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DropboxCopyPathTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<TransferPathInput> {
    const operation = newCopyPathStep<TransferPathInput>({
      stepType: 'DropboxCopyPath',
      annotations: { groupId: 'dropbox-files', groupLabel: 'Dropbox files',
        explanation: 'Copy an entry to an exact destination path.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      copied: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:dropbox-files group-label:"Dropbox files"
// dex:explanation text:"Return the copied result."
class CopyPathCompleted implements Step<MutationResult<EntryMetadata>> {
  readonly inputCodec = jsonCodec<MutationResult<EntryMetadata>>();
  getStepType(): string { return 'DropboxCopyPathCompleted'; }
  execute(_context: Context, result: MutationResult<EntryMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Move an entry to an exact destination path. */
export class MovePathFlow implements Flow<TransferPathInput> {
  private readonly completed = new MovePathCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DropboxMovePathTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<TransferPathInput> {
    const operation = newMovePathStep<TransferPathInput>({
      stepType: 'DropboxMovePath',
      annotations: { groupId: 'dropbox-files', groupLabel: 'Dropbox files',
        explanation: 'Move an entry to an exact destination path.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      moved: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:dropbox-files group-label:"Dropbox files"
// dex:explanation text:"Return the moved result."
class MovePathCompleted implements Step<MutationResult<EntryMetadata>> {
  readonly inputCodec = jsonCodec<MutationResult<EntryMetadata>>();
  getStepType(): string { return 'DropboxMovePathCompleted'; }
  execute(_context: Context, result: MutationResult<EntryMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}
