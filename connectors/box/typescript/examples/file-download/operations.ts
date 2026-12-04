// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newCopyFileStep,
  newCopyFolderStep,
  newCreateFileStep,
  newCreateFolderStep,
  newDeleteFileStep,
  newDeleteFolderStep,
  newGetFileStep,
  newGetFolderStep,
  newListFolderItemsStep,
  newSearchFilesStep,
  newSearchFoldersStep,
  newShareFileStep,
  newShareFolderStep,
  newUpdateFileStep,
  newUpdateFolderStep,
  type BoxFile,
  type BoxFolder,
  type BoxItemPage,
  type Connection,
  type CopyBoxFileInput,
  type CopyBoxFolderInput,
  type CreateBoxFileInput,
  type CreateBoxFolderInput,
  type CreatedBoxFile,
  type CreatedBoxItem,
  type DeleteFileInput,
  type DeleteFolderInput,
  type DeletedBoxItem,
  type GetFileInput,
  type GetFolderInput,
  type ListFolderItemsInput,
  type SearchFilesInput,
  type SearchFoldersInput,
  type ShareBoxFileInput,
  type ShareBoxFolderInput,
  type UpdateBoxFileInput,
  type UpdateBoxFolderInput,
  type UpdatedBoxItem,
} from '@superdurable/connector-box';

const ConnectionName = 'box';


/** Create one named Box folder under a parent folder. */
export class CreateFolderFlow implements Flow<CreateBoxFolderInput> {
  private readonly completed = new CreateFolderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BoxCreateFolderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateBoxFolderInput> {
    const operation = newCreateFolderStep<CreateBoxFolderInput>({
      stepType: 'BoxCreateFolder',
      annotations: { groupId: 'box-management', groupLabel: 'Box',
        explanation: "Create one named Box folder under a parent folder." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:box-management group-label:"Box"
// dex:explanation text:"Return the created result."
class CreateFolderCompleted implements Step<MutationResult<CreatedBoxItem>> {
  getStepType(): string { return 'BoxCreateFolderCompleted'; }
  execute(_context: Context, result: MutationResult<CreatedBoxItem>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Copy a Box file to a parent folder under an explicit name. */
export class CopyFileFlow implements Flow<CopyBoxFileInput> {
  private readonly completed = new CopyFileCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BoxCopyFileTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CopyBoxFileInput> {
    const operation = newCopyFileStep<CopyBoxFileInput>({
      stepType: 'BoxCopyFile',
      annotations: { groupId: 'box-management', groupLabel: 'Box',
        explanation: "Copy a Box file to a parent folder under an explicit name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      copied: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:box-management group-label:"Box"
// dex:explanation text:"Return the copied result."
class CopyFileCompleted implements Step<MutationResult<CreatedBoxItem>> {
  getStepType(): string { return 'BoxCopyFileCompleted'; }
  execute(_context: Context, result: MutationResult<CreatedBoxItem>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Copy a Box folder to a parent folder under an explicit name. */
export class CopyFolderFlow implements Flow<CopyBoxFolderInput> {
  private readonly completed = new CopyFolderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BoxCopyFolderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CopyBoxFolderInput> {
    const operation = newCopyFolderStep<CopyBoxFolderInput>({
      stepType: 'BoxCopyFolder',
      annotations: { groupId: 'box-management', groupLabel: 'Box',
        explanation: "Copy a Box folder to a parent folder under an explicit name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      copied: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:box-management group-label:"Box"
// dex:explanation text:"Return the copied result."
class CopyFolderCompleted implements Step<MutationResult<CreatedBoxItem>> {
  getStepType(): string { return 'BoxCopyFolderCompleted'; }
  execute(_context: Context, result: MutationResult<CreatedBoxItem>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Update the name, parent folder, or shared link audience of a Box file. */
export class UpdateFileFlow implements Flow<UpdateBoxFileInput> {
  private readonly completed = new UpdateFileCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BoxUpdateFileTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateBoxFileInput> {
    const operation = newUpdateFileStep<UpdateBoxFileInput>({
      stepType: 'BoxUpdateFile',
      annotations: { groupId: 'box-management', groupLabel: 'Box',
        explanation: "Update the name, parent folder, or shared link audience of a Box file." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:box-management group-label:"Box"
// dex:explanation text:"Return the updated result."
class UpdateFileCompleted implements Step<MutationResult<UpdatedBoxItem>> {
  getStepType(): string { return 'BoxUpdateFileCompleted'; }
  execute(_context: Context, result: MutationResult<UpdatedBoxItem>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Update the name, parent folder, or shared link audience of a Box folder. */
export class UpdateFolderFlow implements Flow<UpdateBoxFolderInput> {
  private readonly completed = new UpdateFolderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BoxUpdateFolderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateBoxFolderInput> {
    const operation = newUpdateFolderStep<UpdateBoxFolderInput>({
      stepType: 'BoxUpdateFolder',
      annotations: { groupId: 'box-management', groupLabel: 'Box',
        explanation: "Update the name, parent folder, or shared link audience of a Box folder." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:box-management group-label:"Box"
// dex:explanation text:"Return the updated result."
class UpdateFolderCompleted implements Step<MutationResult<UpdatedBoxItem>> {
  getStepType(): string { return 'BoxUpdateFolderCompleted'; }
  execute(_context: Context, result: MutationResult<UpdatedBoxItem>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set the audience for the shared link of a Box file. */
export class ShareFileFlow implements Flow<ShareBoxFileInput> {
  private readonly completed = new ShareFileCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BoxShareFileTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ShareBoxFileInput> {
    const operation = newShareFileStep<ShareBoxFileInput>({
      stepType: 'BoxShareFile',
      annotations: { groupId: 'box-management', groupLabel: 'Box',
        explanation: "Set the audience for the shared link of a Box file." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      shared: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:box-management group-label:"Box"
// dex:explanation text:"Return the shared result."
class ShareFileCompleted implements Step<MutationResult<UpdatedBoxItem>> {
  getStepType(): string { return 'BoxShareFileCompleted'; }
  execute(_context: Context, result: MutationResult<UpdatedBoxItem>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set the audience for the shared link of a Box folder. */
export class ShareFolderFlow implements Flow<ShareBoxFolderInput> {
  private readonly completed = new ShareFolderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BoxShareFolderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ShareBoxFolderInput> {
    const operation = newShareFolderStep<ShareBoxFolderInput>({
      stepType: 'BoxShareFolder',
      annotations: { groupId: 'box-management', groupLabel: 'Box',
        explanation: "Set the audience for the shared link of a Box folder." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      shared: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:box-management group-label:"Box"
// dex:explanation text:"Return the shared result."
class ShareFolderCompleted implements Step<MutationResult<UpdatedBoxItem>> {
  getStepType(): string { return 'BoxShareFolderCompleted'; }
  execute(_context: Context, result: MutationResult<UpdatedBoxItem>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Upload one new bounded file under a Box folder. */
export class CreateFileFlow implements Flow<CreateBoxFileInput> {
  private readonly completed = new CreateFileCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BoxCreateFileTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateBoxFileInput> {
    const operation = newCreateFileStep<CreateBoxFileInput>({
      stepType: 'BoxCreateFile',
      annotations: { groupId: 'box-management', groupLabel: 'Box',
        explanation: "Upload one new bounded file under a Box folder." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:box-management group-label:"Box"
// dex:explanation text:"Return the created result."
class CreateFileCompleted implements Step<MutationResult<CreatedBoxFile>> {
  getStepType(): string { return 'BoxCreateFileCompleted'; }
  execute(_context: Context, result: MutationResult<CreatedBoxFile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read selected metadata for one Box file. */
export class GetFileFlow implements Flow<GetFileInput> {
  private readonly completed = new GetFileCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BoxGetFileTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetFileInput> {
    const operation = newGetFileStep<GetFileInput>({
      stepType: 'BoxGetFile',
      annotations: { groupId: 'box-management', groupLabel: 'Box',
        explanation: "Read selected metadata for one Box file." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:box-management group-label:"Box"
// dex:explanation text:"Return the found result."
class GetFileCompleted implements Step<QueryResult<BoxFile>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<BoxFile>>();
  getStepType(): string { return 'BoxGetFileCompleted'; }
  execute(_context: Context, result: QueryResult<BoxFile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read selected metadata for one Box folder. */
export class GetFolderFlow implements Flow<GetFolderInput> {
  private readonly completed = new GetFolderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BoxGetFolderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetFolderInput> {
    const operation = newGetFolderStep<GetFolderInput>({
      stepType: 'BoxGetFolder',
      annotations: { groupId: 'box-management', groupLabel: 'Box',
        explanation: "Read selected metadata for one Box folder." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:box-management group-label:"Box"
// dex:explanation text:"Return the found result."
class GetFolderCompleted implements Step<QueryResult<BoxFolder>> {
  getStepType(): string { return 'BoxGetFolderCompleted'; }
  execute(_context: Context, result: QueryResult<BoxFolder>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one page of files and folders in a Box folder. */
export class ListFolderItemsFlow implements Flow<ListFolderItemsInput> {
  private readonly completed = new ListFolderItemsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BoxListFolderItemsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListFolderItemsInput> {
    const operation = newListFolderItemsStep<ListFolderItemsInput>({
      stepType: 'BoxListFolderItems',
      annotations: { groupId: 'box-management', groupLabel: 'Box',
        explanation: "List one page of files and folders in a Box folder." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:box-management group-label:"Box"
// dex:explanation text:"Return the listed result."
class ListFolderItemsCompleted implements Step<QueryResult<BoxItemPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<BoxItemPage>>();
  getStepType(): string { return 'BoxListFolderItemsCompleted'; }
  execute(_context: Context, result: QueryResult<BoxItemPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Search accessible Box files by a text query. */
export class SearchFilesFlow implements Flow<SearchFilesInput> {
  private readonly completed = new SearchFilesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BoxSearchFilesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SearchFilesInput> {
    const operation = newSearchFilesStep<SearchFilesInput>({
      stepType: 'BoxSearchFiles',
      annotations: { groupId: 'box-management', groupLabel: 'Box',
        explanation: "Search accessible Box files by a text query." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:box-management group-label:"Box"
// dex:explanation text:"Return the found result."
class SearchFilesCompleted implements Step<QueryResult<BoxItemPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<BoxItemPage>>();
  getStepType(): string { return 'BoxSearchFilesCompleted'; }
  execute(_context: Context, result: QueryResult<BoxItemPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Search accessible Box folders by a text query. */
export class SearchFoldersFlow implements Flow<SearchFoldersInput> {
  private readonly completed = new SearchFoldersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BoxSearchFoldersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SearchFoldersInput> {
    const operation = newSearchFoldersStep<SearchFoldersInput>({
      stepType: 'BoxSearchFolders',
      annotations: { groupId: 'box-management', groupLabel: 'Box',
        explanation: "Search accessible Box folders by a text query." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:box-management group-label:"Box"
// dex:explanation text:"Return the found result."
class SearchFoldersCompleted implements Step<QueryResult<BoxItemPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<BoxItemPage>>();
  getStepType(): string { return 'BoxSearchFoldersCompleted'; }
  execute(_context: Context, result: QueryResult<BoxItemPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one Box file by ID. */
export class DeleteFileFlow implements Flow<DeleteFileInput> {
  private readonly completed = new DeleteFileCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BoxDeleteFileTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteFileInput> {
    const operation = newDeleteFileStep<DeleteFileInput>({
      stepType: 'BoxDeleteFile',
      annotations: { groupId: 'box-management', groupLabel: 'Box',
        explanation: "Delete one Box file by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:box-management group-label:"Box"
// dex:explanation text:"Return the deleted result."
class DeleteFileCompleted implements Step<MutationResult<DeletedBoxItem>> {
  getStepType(): string { return 'BoxDeleteFileCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedBoxItem>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one empty Box folder by ID. */
export class DeleteFolderFlow implements Flow<DeleteFolderInput> {
  private readonly completed = new DeleteFolderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'BoxDeleteFolderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteFolderInput> {
    const operation = newDeleteFolderStep<DeleteFolderInput>({
      stepType: 'BoxDeleteFolder',
      annotations: { groupId: 'box-management', groupLabel: 'Box',
        explanation: "Delete one empty Box folder by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:box-management group-label:"Box"
// dex:explanation text:"Return the deleted result."
class DeleteFolderCompleted implements Step<MutationResult<DeletedBoxItem>> {
  getStepType(): string { return 'BoxDeleteFolderCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedBoxItem>): StepDecision {
    return gracefulComplete(result.value);
  }
}
